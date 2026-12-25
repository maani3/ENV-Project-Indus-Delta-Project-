"""Export the manuscript additions to editable Word, PDF and standalone HTML."""
from pathlib import Path
import re
import base64
import html
import sys
import zipfile

try:
    import docx
except ImportError:
    sys.path.insert(0,'/tmp/indus_energy_deps')
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent
NAME='Climate and Energy Additions'

def parse():
    lines=(ROOT/'Paper Additions.md').read_text().splitlines()
    blocks=[]
    i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():i+=1;continue
        if line.startswith('# '):blocks.append(('title',line[2:]));i+=1
        elif line.startswith('## '):blocks.append(('heading',line[3:]));i+=1
        elif line.startswith('!['):
            blocks.append(('image',re.search(r'\]\((.*?)\)',line).group(1)));i+=1
        elif line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                cells=[x.strip() for x in lines[i].strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',x) for x in cells):rows.append(cells)
                i+=1
            blocks.append(('table',rows))
        else:
            chunk=[line];i+=1
            while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','![')):
                chunk.append(lines[i]);i+=1
            blocks.append(('caption' if re.match(r'(Figure|Table) \d\.',line) else 'paragraph',' '.join(chunk)))
    return blocks

def xml_text(text):
    text=html.escape(text)
    return re.sub(r'(https?://[^\s]+)',r'<link href="\1" color="#147d78">\1</link>',text)

def main():
    blocks=parse()
    doc=Document()
    section=doc.sections[0]
    section.top_margin=Inches(.65);section.bottom_margin=Inches(.65)
    section.left_margin=section.right_margin=Inches(.72)
    normal=doc.styles['Normal'];normal.font.name='Calibri';normal.font.size=Pt(10.5)
    normal.paragraph_format.space_after=Pt(7)
    for name in ['Title','Heading 1']:
        doc.styles[name].font.color.rgb=RGBColor.from_string('173D4B')
    for kind,value in blocks:
        if kind=='title':doc.add_heading(value,0)
        elif kind=='heading':doc.add_heading(value,1)
        elif kind=='image':doc.add_picture(str(ROOT/value),width=Inches(6.75))
        elif kind=='table':
            table=doc.add_table(rows=0,cols=len(value[0]));table.style='Light Shading Accent 1'
            for row in value:
                for cell,text in zip(table.add_row().cells,row):cell.text=text
        else:
            p=doc.add_paragraph(value)
            if kind=='caption':
                for r in p.runs:r.italic=True;r.font.size=Pt(9)
    doc.save(ROOT/(NAME+'.docx'))

    fontdir=Path('/usr/share/fonts/truetype/dejavu')
    pdfmetrics.registerFont(TTFont('Body',str(fontdir/'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('BodyBold',str(fontdir/'DejaVuSans-Bold.ttf')))
    pdfmetrics.registerFont(TTFont('BodyItalic',str(fontdir/'DejaVuSans-Oblique.ttf')))
    pdfmetrics.registerFontFamily('Body',normal='Body',bold='BodyBold',italic='BodyItalic',boldItalic='BodyBold')
    styles={
        'paragraph':ParagraphStyle('p',fontName='Body',fontSize=9.5,leading=14,spaceAfter=8,textColor=colors.HexColor('#253747')),
        'title':ParagraphStyle('title',fontName='BodyBold',fontSize=21,leading=27,spaceAfter=15,textColor=colors.HexColor('#173D4B')),
        'heading':ParagraphStyle('h',fontName='BodyBold',fontSize=13,leading=18,spaceBefore=15,spaceAfter=9,keepWithNext=True,textColor=colors.HexColor('#147d78')),
        'caption':ParagraphStyle('cap',fontName='BodyItalic',fontSize=8,leading=11,spaceAfter=12,textColor=colors.HexColor('#536977')),
        'cell':ParagraphStyle('cell',fontName='Body',fontSize=8,leading=11),
        'headcell':ParagraphStyle('headcell',fontName='BodyBold',fontSize=8,leading=11,textColor=colors.white)
    }
    story=[]
    width=495.28
    for kind,value in blocks:
        if kind=='image':
            w,h=ImageReader(str(ROOT/value)).getSize()
            story.append(Image(str(ROOT/value),width=width,height=width*h/w))
            story.append(Spacer(1,6))
        elif kind=='table':
            n=len(value[0]);data=[]
            for i,row in enumerate(value):data.append([Paragraph(xml_text(x),styles['headcell' if i==0 else 'cell']) for x in row])
            t=Table(data,colWidths=[width/n]*n,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#173D4B')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#edf5f3'),colors.white]),
                ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
                ('LINEBELOW',(0,-1),(-1,-1),.5,colors.HexColor('#c3d5d3'))]))
            story.extend([t,Spacer(1,8)])
        else:story.append(Paragraph(xml_text(value),styles[kind]))
    def footer(c,d):
        c.saveState();c.setFont('Body',8);c.setFillColor(colors.HexColor('#64757c'))
        c.drawString(50,27,'Indus Delta | Climate Change Governance | Additional analyses')
        c.drawRightString(545,27,str(d.page));c.restoreState()
    SimpleDocTemplate(str(ROOT/(NAME+'.pdf')),pagesize=(595.28,841.89),leftMargin=50,rightMargin=50,topMargin=45,bottomMargin=45,
                      title=NAME,author='Indus Delta project group').build(story,onFirstPage=footer,onLaterPages=footer)

    h=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+NAME+'</title>',
       '<style>body{margin:0;background:#edf3f2;color:#253747;font:17px/1.65 system-ui,sans-serif}main{max-width:1050px;margin:35px auto;padding:45px 55px;background:white;border-radius:12px}h1{font-size:36px;line-height:1.15;color:#173d4b}h2{font-size:25px;line-height:1.3;margin-top:48px;color:#147d78}p{max-width:92ch}figure{margin:25px 0}img{width:100%}.caption{font-size:14px;color:#536977}table{width:100%;border-collapse:collapse;font-size:14px;margin:20px 0}td,th{padding:12px;text-align:left;vertical-align:top}th{background:#173d4b;color:white}tr:nth-child(even){background:#edf5f3}a{color:#147d78;overflow-wrap:anywhere}@media(max-width:700px){main{margin:0;padding:20px}h1{font-size:28px}table{font-size:12px}td,th{padding:6px}}@media print{body{background:white}main{margin:0;padding:0}h2{break-after:avoid}figure,table{break-inside:avoid}}</style><main>']
    for kind,value in blocks:
        if kind in ['title','heading']:h.append(f'<{"h1" if kind=="title" else "h2"}>{html.escape(value)}</{"h1" if kind=="title" else "h2"}>')
        elif kind=='image':
            b=base64.b64encode((ROOT/value).read_bytes()).decode()
            h.append(f'<figure><img src="data:image/png;base64,{b}" alt="{html.escape(Path(value).stem)}"></figure>')
        elif kind=='table':
            h.append('<table>')
            for i,row in enumerate(value):
                tag='th' if i==0 else 'td';h.append('<tr>'+''.join(f'<{tag}>{html.escape(x)}</{tag}>' for x in row)+'</tr>')
            h.append('</table>')
        else:
            text=re.sub(r'(https?://[^\s]+)',r'<a href="\1">\1</a>',html.escape(value))
            h.append(f'<p class="{kind}">{text}</p>')
    h.append('</main></html>')
    (ROOT/(NAME+'.html')).write_text('\n'.join(h))
    print('Saved editable Word, PDF, and standalone HTML documents.')

if __name__=='__main__':main()
