"""A5 page composition shared by the PDF and editable HTML proof."""
import json, itertools
from html import escape
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.lib.pagesizes import A5
from PIL import Image

W,H=A5
def runs(s,face):
    for ascii_,chunk in itertools.groupby(s,lambda c: ord(c)<256):
        yield ''.join(chunk),face if ascii_ else 'Zine'

def measure(s,size,face='Times-Roman'):
    return sum(stringWidth(v,f,size) for v,f in runs(s,face))

def lines(s,w,size):
    result=[]
    for line in s.split('\n'):
        current=''
        for ch in line:
            if measure(current+ch,size)>w and current:
                cut=len(current)
                if ch.isascii() and ch.isalnum() and ' ' in current:
                    cut=current.rfind(' ')+1
                elif ch in '。，、！？）」：':
                    cut=max(1,cut-1)
                result.append(current[:cut].strip())
                current=current[cut:].lstrip()
            current+=ch
        result.append(current.strip())
    return result if s else []

class Book:
    def __init__(self,folder,theme):
        self.folder=folder
        self.canvas=Canvas(str(folder.with_suffix('.pdf')),pagesize=A5,pageCompression=1)
        self.theme=theme
        self.html=[]
        self.warnings=[]

    def box(self,x,y,w,h,color):
        self.canvas.setFillColor(HexColor(color))
        self.canvas.rect(x,H-y-h,w,h,fill=1,stroke=0)
        self.html.append(f'<div style="left:{x}pt;top:{y}pt;width:{w}pt;height:{h}pt;background:{color}"></div>')

    def put(self,s,x,y,width,size,color,face='Times-Roman',right=False,minimum=8):
        if not s:
            return
        if any(ord(c)<32 for c in s):
            raise ValueError(f'Page {self.n}: linebreak only allowed in body')
        while measure(s,size,face)>width and size>minimum:
            size-=.25
        w=measure(s,size,face)
        if w>width+.01 or x+width>W+.5 or y+size>H:
            raise ValueError(f'Page {self.n}: shorten {s[:35]}')
        if right:
            x+=width-w
        family='monospace' if face.startswith('Courier') else 'Georgia,"Noto Serif CJK SC",SimSun,serif'
        self.html.append(f'<span style=\'left:{x}pt;top:{y}pt;color:{color};font:{size}pt {family}\'>{escape(s)}</span>')
        self.canvas.setFillColor(HexColor(color))
        for v,f in runs(s,face):
            self.canvas.setFont(f,size)
            self.canvas.drawString(x,H-y-size,v)
            x+=stringWidth(v,f,size)

    def paragraph(self,s,x,y,width,size,limit):
        for line in lines(s,width,size):
            if y+size>limit:
                raise ValueError(f'Page {self.n}: shorten or split body text')
            self.put(line,x,y,width,size,self.ink)
            y+=size*1.72

    def pics(self,p,top,bottom):
        ids=p.get('photos',[])
        if not ids:
            return
        rows=p.get('rows') or {1:[1],2:[2],3:[1,2],4:[2,2],5:[2,3],6:[3,3]}[len(ids)]
        dims={}
        for sid in ids:
            with Image.open(self.folder/'media'/f'{sid}.jpg') as img:
                dims[sid]=img.size
        gap=5
        groups=[]
        j=0
        for m in rows:
            batch=ids[j:j+m]
            ratios=[dims[s][0]/dims[s][1] for s in batch]
            groups.append((batch,ratios,(self.w-gap*(m-1))/sum(ratios)))
            j+=m
        usable=bottom-top-gap*(len(groups)-1)
        if usable<55:
            raise ValueError(f'Page {self.n}: no room for photographs')
        scale=min(1,usable/sum(g[2] for g in groups))
        y=top+(usable-sum(g[2] for g in groups)*scale)/2
        for batch,ratios,full in groups:
            height=full*scale
            x=self.left+(self.w-(sum(ratios)*height+gap*(len(batch)-1)))/2
            for sid,r in zip(batch,ratios):
                width=r*height
                mm=round(min(width,height)*25.4/72,1)
                ppi=round(dims[sid][0]*72/width)
                if mm<29 or (self.folder.name=='print' and ppi<220):
                    self.warnings.append(dict(page=self.n,id=sid,ppi=ppi,short_side_mm=mm))
                if mm<16:
                    raise ValueError(f'Page {self.n}: {sid} too small. Split page or change rows.')
                rel=f'media/{sid}.jpg'
                if p['kind']=='country':
                    self.box(x-4,y-4,width+8,height+8,'#FFFFFF')
                self.canvas.drawImage(str(self.folder/rel),x,H-y-height,width,height)
                self.html.append(f'<img src="{rel}" alt="{sid}" style="left:{x}pt;top:{y}pt;width:{width}pt;height:{height}pt">')
                if p['kind']=='country':
                    self.box(x+width*.5-23,y-8,46,9,'#E5CE94')
                x+=width+gap
            y+=height+gap

    def page(self,n,p,items):
        self.n=n
        k=p['kind']
        l=self.left=37 if n%2 else 31
        w=self.w=W-68
        bg,self.ink,accent,aux=self.theme[p.get('tone','paper')]
        self.html.append('<section>')
        self.box(0,0,W,H,bg)
        if k=='country' and p.get('tone','paper')=='paper':
            self.box(0,0,W*.34,H,'#E1DBCD')
        def meta(s,x,y,w,right=False):
            self.put(s,x,y,w,8.5,aux,'Courier-Bold',right)
        def title(y,width=w,size=23):
            self.put(p['title'],l,y,width,size,accent,'Times-Bold',minimum=14)
        meta(p.get('date'),l,24,w*.46)
        meta(p.get('place'),l+w*.47,24,w*.53,True)
        if k!='cover':
            self.put(f'{n:03d}',l, H-33,w,9,accent,'Times-Bold',n%2==1)
            meta(p.get('footer') or p.get('country'),l+(34 if not n%2 else 0),H-33,w-34,n%2==0)
        body=p.get('body','')
        label=p.get('label','')
        if k=='cover':
            self.pics(p,57,417)
            self.box(l,442,w,1,aux)
            meta(label,l,458,w)
            title(477,size=33)
            self.paragraph(body,l,527,w,11,570)
        elif k=='contents':
            meta(label,l,61,w)
            title(81,size=26)
            self.box(l,128,w,.7,aux)
            idx=int(p.get('index',0))*11
            for j,(num,day,t) in enumerate(items[idx:idx+11]):
                y=143+j*32
                meta(day,l,y+1,84)
                self.put(t,l+92,y-1,w-123,11,self.ink,'Times-Bold',minimum=9)
                self.put(f'{num:03d}',l+w-27,y,27,10,aux,'Times-Bold',True)
                self.box(l,y+17,w,.35,'#B1ADA0')
            self.box(l,503,w,.6,aux)
            for j in range(11):
                self.box(l+(w-3)*j/10,502,3,3,aux)
            self.paragraph(body,l,520,w,9.5,551)
        elif k=='country':
            meta(label,l,59,w)
            title(74,size=30)
            self.pics(p,131,395)
            meta(p.get('route'),l,417,w)
            self.box(l,443,39,1,accent)
            self.paragraph(body,l,461,w-10,11,548)
        elif k in ('letter','closing'):
            body_h=19.78*len(lines(body,w-12,11.5))
            top=min(300,540-88-body_h)
            if top<62:
                raise ValueError(f'Page {n}: split letter')
            if p.get('photos'):
                self.pics(p,53,top-18)
            else:
                top=min(top,155)
            meta(label,l,top,w)
            title(top+17)
            self.box(l,top+62,40,1,self.ink)
            self.paragraph(body,l,top+83,w-12,11.5,548)
        else:
            body_w=w*.53
            text_h=max(49,len(lines(body,body_w,10))*17.2)
            top=bool(p.get('top'))
            y=58 if top else 540-text_h
            meta(label,l,y,w*.42)
            title(y+18,w*.43,17)
            self.paragraph(body,l+w-body_w,y,body_w,10,547)
            self.pics(p,77+text_h if top else 53,540 if top else y-18)
        self.html.append('</section>')
        self.canvas.showPage()

def export(folder,pages,items,theme):
    import pypdfium2 as pdfium
    obj=Book(folder,theme)
    for n,p in enumerate(pages,1):
        obj.page(n,p,items)
    obj.canvas.save()
    css=f'@page{{size:A5;margin:0}}body{{margin:0;background:#aaa}}section{{position:relative;width:{W}pt;height:{H}pt;break-after:page;margin:auto}}section>*{{position:absolute;white-space:pre}}'
    (folder/'index.html').write_text('<!doctype html><meta charset="utf-8"><title>Travel Zine</title><style>'+css+'</style>'+''.join(obj.html),encoding='utf8')
    with pdfium.PdfDocument(str(folder.with_suffix('.pdf'))) as doc:
        if len(doc)!=len(pages):
            raise ValueError('Unexpected pagination')
        if folder.name=='screen':
            thumbs=folder.parent/'preview'
            thumbs.mkdir()
            for i in range(len(doc)):
                pg=doc[i]
                pg.render(scale=1.75).to_pil().save(thumbs/f'{i+1:03d}.jpg',quality=90)
                pg.close()
    return obj.warnings
