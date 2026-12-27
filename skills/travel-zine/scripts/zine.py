"""Travel Zine Studio. Usage: python zine.py --help"""
import argparse, json, shutil, math, re
from pathlib import Path
from datetime import date
from collections import Counter
from photos import scan, still, source, digest, save_json, write_csv

ASSETS=Path(__file__).resolve().parents[1]/'assets'
KINDS={'cover':(1,1),'letter':(0,1),'contents':(0,0),'country':(1,1),
       'journal':(1,6),'feature':(1,1),'closing':(0,1)}

def load(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def validate(book, inventory):
    pages=book['pages']
    if not pages or pages[0]['kind']!='cover':
        raise ValueError('Start with a cover.')
    missing=set(book.get('countries',[]))-{p.get('country') for p in pages if p['kind']=='country'}
    if missing:
        raise ValueError(f'Missing country opener(s): {missing}')
    for n,p in enumerate(pages,1):
        kind=p['kind']
        lo,hi=KINDS[kind]
        ids=p.get('photos',[])
        if not lo<=len(ids)<=hi or len(ids)!=len(set(ids)):
            raise ValueError(f'Page {n}: expected {lo}..{hi} distinct photos')
        if not p.get('title') or p.get('tone','paper') not in ('paper','sand','night','coffee'):
            raise ValueError(f'Page {n}: missing title or unknown tone')
        if kind=='country' and (not p.get('country') or not p.get('body')):
            raise ValueError(f'Page {n}: country and a short note required')
        for sid in ids:
            if not re.fullmatch(r'P[0-9]{5,}',sid):
                raise ValueError('Invalid photo ID')
            row=inventory[sid]
            if not row['sha256'] or row['status']=='剔除' or row['scope']=='outside?':
                raise ValueError(f'Page {n}: check exclusion or date for {sid}')
        if 'rows' in p and (kind!='journal' or not all(type(r)==int and 1<=r<=3 for r in p['rows']) or sum(p['rows'])!=len(ids)):
            raise ValueError(f'Page {n}: invalid row sizes')
    return pages

def spreads(pdf,dest):
    from pypdf import PdfReader,PdfWriter,Transformation
    pages=PdfReader(pdf).pages
    output=PdfWriter()
    output.add_page(pages[0])
    for i in range(1,len(pages),2):
        a=pages[i]
        if i+1==len(pages):
            output.add_page(a)
            break
        w,h=float(a.mediabox.width),float(a.mediabox.height)
        pair=output.add_blank_page(width=w*2,height=h)
        pair.merge_page(a)
        pair.merge_transformed_page(pages[i+1],Transformation().translate(tx=w))
    output.write(dest)

def build(args):
    root,work=args.photos.resolve(),args.work.resolve()
    if work.is_relative_to(root) or root.is_relative_to(work):
        raise ValueError('Keep the work directory separate from originals')
    if not args.edition or not all(c.isalnum() or c in '_-' for c in args.edition):
        raise ValueError('Choose a new edition name using letters, digits, _ or -')
    inventory={r['id']:r for r in load(work/'inventory.json')}
    book=load(work/'book.json')
    pages=validate(book,inventory)
    items=[(n,p.get('date',''),p['toc']) for n,p in enumerate(pages,1) if p.get('toc')]
    indexes=[int(p.get('index',0)) for p in pages if p['kind']=='contents']
    if indexes and indexes!=list(range(math.ceil(len(items)/11))):
        raise ValueError('Use one numbered contents page per 11 entries, index starting at 0.')
    dest=work/args.edition
    dest.mkdir(exist_ok=False)
    shutil.copyfile(work/'book.json',dest/'book.json')
    usage={}
    chapters=[]
    for n,p in enumerate(pages,1):
        chapters.append(dict(page=n,kind=p['kind'],date=p.get('date',''),place=p.get('place',''),title=p['title'],photos=' '.join(p.get('photos',[]))))
        for sid in p.get('photos',[]):
            usage.setdefault(sid,[]).append(n)
    write_csv(dest/'pages.csv',chapters)
    rows=[]
    for sid,r in inventory.items():
        row=dict(r,pages=' '.join(map(str,usage.get(sid,[]))))
        if sid in usage:
            row.update(status='保留',section=' / '.join(pages[n-1]['title'] for n in usage[sid]))
            row['reason']=book.get('reasons',{}).get(sid,r['reason'] if r['status']=='保留' else '入选 · '+row['section'])
        rows.append(row)
    write_csv(dest/'selection.csv',rows)
    (dest/'pending.md').write_text('# 待确认\n\n'+'\n'.join('- '+str(x) for x in book.get('pending',[]))+'\n',encoding='utf8')
    versions=['screen'] if args.proof else ['screen','print']
    for ver in versions:
        (dest/ver/'media').mkdir(parents=True)
    for sid in usage:
        r=inventory[sid]
        path=source(root,r['file'])
        if digest(path)!=r['sha256']:
            raise ValueError(f'Original changed: {sid}. Rescan.')
        im,_=still(path,2400 if not args.proof else 1250)
        for ver in reversed(versions):
            if ver=='screen':
                im.thumbnail((1250,1250))
            im.save(dest/ver/'media'/f'{sid}.jpg',quality=94 if ver=='print' else 82,subsampling=0 if ver=='print' else 2)
    from layout import export
    from fonts import setup
    setup("".join(str(p.get(key,"")) for p in pages for key in ("title","label","date","place","country","body","footer","route","toc")))
    theme_path=work/'theme.json'
    if theme_path.is_symlink():
        raise ValueError('Use a local theme file')
    if not theme_path.exists():
        shutil.copyfile(ASSETS/'theme.json',theme_path)
    theme=load(theme_path)
    if not all(len(colors)==4 and all(re.fullmatch(r'#[0-9a-fA-F]{6}',v) for v in colors) for colors in theme.values()):
        raise ValueError('Expected four hex colors per theme')
    save_json(dest/'theme.json',theme)
    warnings=[]
    for ver in versions:
        warnings+=export(dest/ver,pages,items,theme)
    spreads(dest/'screen.pdf',dest/'spreads.pdf')
    stats=dict(pages=len(pages),unique=len(usage),placements=sum(map(len,usage.values())),
               duplicates={sid:n for sid,n in usage.items() if len(n)>1},
               dates=dict(Counter(inventory[i]['taken'][:10] or '?' for i in usage)),
               countries=dict(Counter(pages[ns[0]-1].get('country') or '?' for ns in usage.values())),
               scanned=len(inventory),readable=sum(bool(r['sha256']) for r in rows),
               review_size=warnings)
    save_json(dest/'usage.json',stats)
    print(dest, len(pages),'pages;',len(usage),'distinct images;',len(warnings),'size warnings')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    s=commands.add_parser('scan')
    s.add_argument('photos',type=Path)
    s.add_argument('out',type=Path)
    for flag in ('--start','--end'):
        s.add_argument(flag,type=date.fromisoformat)
    b=commands.add_parser('build')
    b.add_argument('photos',type=Path)
    b.add_argument('work',type=Path)
    b.add_argument('--edition',default='final')
    b.add_argument('--proof',action='store_true')
    args=parser.parse_args()
    (scan if args.command=='scan' else build)(args)
