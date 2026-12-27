"""Read only still images. Keep the scan separate from all publishing assets."""
import csv, hashlib, re, json, warnings
from collections import Counter
from pathlib import Path
from datetime import datetime, date
from PIL import Image, ImageOps, ImageDraw, ImageStat
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

EXT = {'.jpg','.jpeg','.jfif','.webp','.png','.tif','.tiff','.bmp','.heic','.heif','.avif'}
FORMATS = [name for name in ("JPEG","PNG","WEBP","TIFF","BMP","AVIF","HEIF") if name in Image.registered_extensions().values()]
warnings.simplefilter('error', Image.DecompressionBombWarning)

def source(root, name):
    # Reject paths outside the image set, including symlinks in a supplied manifest.
    path = root / name
    if (Path(name).is_absolute() or '..' in Path(name).parts or path.suffix.lower() not in EXT
        or path.resolve() != path or not path.is_file()):
        raise ValueError(f'Unsafe or missing still image: {name!r}')
    return path

def still(path, size):
    with Image.open(path, formats=FORMATS) as im:
        if getattr(im,'is_animated',False) or getattr(im,'n_frames',1)!=1:
            raise ValueError('multi-frame')
        w,h = im.size
        ex = im.getexif()
        try:
            sub = ex.get_ifd(34665)
            stamp = str(sub.get(36867) or ex.get(36867) or '')
            offset = str(sub.get(36881) or ex.get(36881) or '')
            gps = bool(ex.get(34853))
        except Exception:
            stamp,offset,gps = '','',False
        if ex.get(274,1) in (5,6,7,8):
            w,h = h,w
        im.draft('RGB',(size,size))
        im.thumbnail((size,size),Image.Resampling.LANCZOS)
        img = ImageOps.exif_transpose(im).convert('RGBA')
        rgb = Image.new('RGB',img.size,'white')
        rgb.paste(img,mask=img.getchannel('A'))
        return rgb, (w,h,stamp,offset,gps)

def save_json(path,obj):
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def write_csv(path, rows):
    if not rows:
        return
    with path.open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        for r in rows:
            writer.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v)
                             for k,v in r.items()})

def timestamp(stamp, filename):
    try:
        return datetime.strptime(stamp,'%Y:%m:%d %H:%M:%S').isoformat(),'EXIF'
    except ValueError:
        pass
    m = re.search(r'(?<!\d)((?:19|20)\d\d)[-_]?(\d\d)[-_]?(\d\d)(?!\d)',filename)
    if m:
        try:
            return date(*map(int,m.groups())).isoformat(),'filename?'
        except ValueError:
            pass
    return '','unknown'

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def scan(args):
    root,out = args.photos.resolve(),args.out.resolve()
    if not root.is_dir() or out.is_relative_to(root) or root.is_relative_to(out):
        raise ValueError('Choose a photo folder and a separate new output directory.')
    if args.start and args.end and args.start>args.end:
        raise ValueError('Invalid date range')
    files = sorted(p for p in root.rglob('*') if p.suffix.lower() in EXT and p.is_file()
                   and not p.is_symlink() and p.resolve()==p and not p.name.startswith('._'))
    if not files:
        raise ValueError('No supported still images found.')
    out.mkdir(parents=True,exist_ok=False)
    sheets=out/'sheets'
    sheets.mkdir()
    rows,seen,near=[],{},{}
    for i,p in enumerate(files):
        sid=f'P{i+1:05d}'
        if i%24==0:
            board=Image.new('RGB',(1200,1350),'#f6f2e9')
            draw=ImageDraw.Draw(board)
        x,y=i%4*300,i%24//4*225
        row=dict(id=sid,file=p.relative_to(root).as_posix(),format=p.suffix.lower()[1:],
                 width='',height='',taken='',offset='',evidence='unknown',gps=False,scope='unknown',
                 place='待确认',status='候选',reason='',section='',sha256='',similar='')
        try:
            im,(w,h,t,z,g)=still(p,280)
            when,kind=timestamp(t,p.stem)
            day=date.fromisoformat(when[:10]) if when else None
            outside=bool(day and ((args.start and day<args.start) or (args.end and day>args.end)))
            scope='outside?' if outside else ('in' if day and kind=='EXIF' and (args.start or args.end) else 'unknown')
            sha=digest(p)
            row.update(width=w,height=h,taken=when,offset=z,evidence=kind,gps=g,scope=scope,sha256=sha)
            grey=im.convert('L')
            data=grey.resize((9,8)).tobytes()
            dh=sum(1<<(a*8+b) for a in range(8) for b in range(8) if data[a*9+b]>data[a*9+b+1])
            hints=[]
            if sha in seen:
                hints.append('完全重复 '+seen[sha])
                row['status']='剔除'
            else:
                seen[sha]=sid
                other=next((n for n,d in reversed(list(near.items())) if (d^dh).bit_count()<=4),None)
                if other:
                    hints.append('近似，需目检')
                    row['similar']=other
                near[sid]=dh
                if len(near)>100:
                    del near[next(iter(near))]
            if outside:
                hints.append('疑似行程外，核对本地时间')
            if kind!='EXIF':
                hints.append('时间待确认')
            if min(w,h)<640:
                hints.append('小图')
            if not 12 <= ImageStat.Stat(grey).mean[0] <= 245:
                hints.append('检查曝光')
            row['reason']=' / '.join(hints or ['待目检'])
            im.thumbnail((282,183))
            board.paste(im,(x+(300-im.width)//2,y+7+(183-im.height)//2))
        except (OSError,ValueError,Image.DecompressionBombWarning,Image.DecompressionBombError,SyntaxError,KeyError,IndexError) as exc:
            optional=p.suffix.lower() in {'.heic','.heif','.avif'}
            row.update(status='候选' if optional else '剔除',reason='无法解码或多帧，检查格式与解码器 '+type(exc).__name__,sha256='')
            draw.text((x+100,y+80),'SKIPPED',fill='#98391d',font_size=16)
        draw.text((x+10,y+193),sid+'   '+row['taken'][:10]+'  '+row['scope'],font_size=14,fill='#203844')
        rows.append(row)
        if i%24==23 or i==len(files)-1:
            board.crop((0,0,1200,y+225)).save(sheets/f'{i//24+1:04}.jpg',quality=87)
    rows.sort(key=lambda r:(r['taken'] or 'Z',r['id']))
    dates=[r['taken'] for r in rows if r['evidence']=='EXIF']
    summary=dict(total=len(rows),readable=sum(bool(r['sha256']) for r in rows),
                 exif_range=[min(dates),max(dates)] if dates else [],
                 **{key:dict(Counter(r[key] for r in rows)) for key in ('format','evidence','scope','status')})
    save_json(out/'inventory.json',rows)
    save_json(out/'summary.json',summary)
    write_csv(out/'selection.csv',rows)
    save_json(out/'book.json',dict(title='旅行手记',countries=[],pages=[]))
    print(json.dumps(summary,ensure_ascii=False))
