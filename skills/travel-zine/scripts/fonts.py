"""Prepare an embedded subset for CJK and other non-Latin text."""
import io, os, subprocess, shutil
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont

def choose():
    if os.environ.get('ZINE_FONT'):
        return os.environ['ZINE_FONT'],int(os.environ.get('ZINE_FACE','0'))
    if shutil.which('fc-match'):
        match=subprocess.check_output(['fc-match','-f','%{file}|%{index}','Noto Serif CJK SC:lang=zh-cn']).decode()
        file,idx=match.split('|')
        if file:
            return file,int(idx or 0)
    for file in ['C:/Windows/Fonts/simsun.ttc','/System/Library/Fonts/Supplemental/Songti.ttc']:
        if Path(file).is_file():
            return file,0
    raise ValueError('Set ZINE_FONT to an embeddable TTF, OTF or TTC for this language.')

def setup(content):
    chars=set(c for c in content if ord(c)>255)
    if not chars:
        return
    from fontTools.ttLib import TTFont, newTable
    from fontTools import subset
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    file,index=choose()
    font=TTFont(file,fontNumber=index)
    if (font['OS/2'].fsType & 0x302) or 'fvar' in font:
        raise ValueError('Choose a static font allowing embedding and subsetting.')
    missing=sorted(ord(c) for c in chars if ord(c) not in font.getBestCmap())
    if missing:
        raise ValueError(f'ZINE_FONT lacks {list(map(chr,missing[:8]))}. Select a suitable font.')
    options=subset.Options()
    options.layout_features=[]
    sub=subset.Subsetter(options=options)
    sub.populate(text=''.join(chars)+' A')
    sub.subset(font)
    if 'CFF ' in font:
        # ReportLab embeds TrueType outlines. Convert only the glyphs in the book.
        glyphs=font.getGlyphSet()
        outlines={}
        for name in font.getGlyphOrder():
            pen=TTGlyphPen(None)
            glyphs[name].draw(Cu2QuPen(pen,font['head'].unitsPerEm/1500,reverse_direction=True))
            outlines[name]=pen.glyph()
        del font['CFF ']
        font.sfntVersion='\x00\x01\x00\x00'
        font['glyf']=newTable('glyf')
        font['glyf'].glyphs=outlines
        font['glyf'].glyphOrder=font.getGlyphOrder()
        font['loca']=newTable('loca')
        maxima=font['maxp']
        maxima.tableVersion=0x10000
        for key in 'maxZones maxTwilightPoints maxStorage maxFunctionDefs maxInstructionDefs maxStackElements maxSizeOfInstructions'.split():
            setattr(maxima,key,1 if key=='maxZones' else 0)
        font['post'].formatType=3.0
    buf=io.BytesIO()
    font.save(buf)
    buf.seek(0)
    pdfmetrics.registerFont(RLFont('Zine',buf))
