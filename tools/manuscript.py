"""Render the versioned Markdown article to editable Word. Requires python-docx."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement as OX
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
base=Path(__file__).resolve().parents[1]/'manuscript'
doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.5)
sec.page_height=Inches(11)
sec.left_margin=sec.right_margin=Inches(1)
sec.top_margin=sec.bottom_margin=Inches(.95)
sec.header_distance=sec.footer_distance=Inches(.48)
color=RGBColor.from_string
navy='153148';green='006755';gray='445967'
normal=doc.styles['Normal']
normal.font.name='Times New Roman'
normal.font.size=Pt(12)
normal.font.color.rgb=color('162936')
normal.paragraph_format.line_spacing=1.08
normal.paragraph_format.space_after=Pt(7)
normal.paragraph_format.widow_control=True
for style,size,c in [('Title',21,navy),('Heading 1',16,navy),('Heading 2',13,green)]:
    st=doc.styles[style]
    st.font.name='Times New Roman'
    st.font.size=Pt(size)
    st.font.color.rgb=color(c)
    st.font.bold=True
    st.paragraph_format.space_before=Pt(6)
    st.paragraph_format.space_after=Pt(6)
    st.paragraph_format.line_spacing=1.02
    for node in st.element.xpath('.//w:pBdr|.//w:spacing[@w:val]'):node.getparent().remove(node)
    for x in st.element.xpath('.//w:rFonts'):
        for attr in ('asciiTheme','hAnsiTheme'):x.attrib.pop(qn('w:'+attr),None)
def font(run,size,c,b=False,name='Arial'):
    run.font.name=name;run.font.size=Pt(size);run.font.bold=b;run.font.color.rgb=color(c)
def line(p,side):
    b=OX('w:pBdr');el=OX('w:'+side)
    for k,v in [('val','single'),('sz','7'),('space','5'),('color','C3D6D9')]:el.set(qn('w:'+k),v)
    b.append(el);p._p.get_or_add_pPr().append(b)
def bar(p,head=True):
    p.style='Normal'
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.48), WD_TAB_ALIGNMENT.RIGHT)
    p.paragraph_format.space_after=Pt(0)
    if head:
        font(p.add_run('CD104     /     ROOT PROTEOMICS'),9,green,True)
        font(p.add_run('\tRESEARCH ARTICLE     ·     REANALYSIS'),8,gray)
        line(p,'bottom')
    else:
        font(p.add_run('Manuscript for investigator review     ·     v1.0'),9,gray)
        font(p.add_run('\tWheat root proteome     /     '),9,gray)
        field=OX('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
        line(p,'top')
bar(sec.header.paragraphs[0]);bar(sec.footer.paragraphs[0],False)
def link(p,txt,url):
    el=OX('w:hyperlink');el.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    r=p.add_run(txt)
    r.font.color.rgb=color(green);r.underline=True
    el.append(r._r);p._p.append(el)
def rich(p,s):
    for t in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*|\[[^\]]+\]\(https?://[^)]+\))',s):
        if not t:continue
        if t.startswith('[') and '](' in t:link(p,*t[1:-1].split('](',1))
        elif t.startswith('**'):p.add_run(t[2:-2]).bold=True
        elif t.startswith('*'):p.add_run(t[1:-1]).italic=True
        else:p.add_run(t)
def table(t):
    lines=[line.strip('|').split('|') for line in t.splitlines() if '---' not in line]
    tab=doc.add_table(rows=len(lines),cols=4)
    tab.autofit=False;tab.alignment=WD_TABLE_ALIGNMENT.CENTER
    widths=[1.44,1.84,1.36,1.86] if 'Treatment' in t else [2.13,1.17,1.13,2.07]
    for col,w in zip(tab.columns,widths):col.width=Inches(w)
    for i,items in enumerate(lines):
        for j,val in enumerate(items):
            cell=tab.cell(i,j);cell.width=Inches(widths[j])
            fill=OX('w:shd');fill.set(qn('w:fill'),navy if i==0 else ('EFF5F6' if i%2 else 'F9FAFB'))
            cell._tc.get_or_add_tcPr().append(fill)
            p=cell.paragraphs[0];fmt=p.paragraph_format
            fmt.space_before=fmt.space_after=Pt(4);fmt.line_spacing=1
            if j and 'Contrast' in t:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            font(p.add_run(val.strip()),10,navy if i else 'FFFFFF',not i or not j)
    tab.rows[0]._tr.get_or_add_trPr().append(OX('w:tblHeader'))
src=(base/'article.md').read_text()
doc.core_properties.title=src.splitlines()[0][2:].replace('*','')
doc.core_properties.author='CD104 study | Scientific lead: Marise Fonseca dos Santos'
doc.core_properties.subject='Reanalysis of the 2021 UFPR dissertation data'
doc.core_properties.comments='Working manuscript for investigator review'
prev=''
for i,block in enumerate(src.strip().split('\n\n')):
    s=block.strip()
    if s=='<!-- page -->':prev='page';continue
    if s.startswith('|'):table(s);prev='table';continue
    if s.startswith('!['):
        path=base/s.split('](')[1][:-1]
        p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after=Pt(2);p.paragraph_format.keep_with_next=True
        shape=p.add_run().add_picture(str(path),width=Inches(6.35 if path.name=='figure-1.png' else 5.95))
        shape._inline.docPr.set('descr',s[2:].split('](')[0])
    elif s.startswith('#'):
        depth=len(s)-len(s.lstrip('#'))
        p=doc.add_paragraph(style=['Title','Heading 1','Heading 2'][depth-1])
        rich(p,s[depth+1:])
    else:
        p=doc.add_paragraph();fmt=p.paragraph_format
        if s.startswith(('*Figure','*Table')):
            fmt.line_spacing=1.03
            font(p.add_run(s[1:-1]),10,gray,False,'Times New Roman')
        else:
            if re.match(r'^\d+\. ',s):
                fmt.left_indent=Inches(.31);fmt.first_line_indent=Inches(-.31)
                fmt.line_spacing=1.03;fmt.space_after=Pt(7)
                s=s.replace('. ','.\t',1);fmt.tab_stops.add_tab_stop(Inches(.31))
                p.style='Bibliography' if 'Bibliography' in doc.styles else 'Normal'
            rich(p,s)
            if re.match(r'^\d+\.|\bStudy conception',s):
                for r in p.runs:r.font.size=Pt(11)
                for x in p._p.xpath('.//w:hyperlink//w:rPr'):
                    size=OX('w:sz');size.set(qn('w:val'),'21');x.append(size)
    if prev=='page':p.paragraph_format.page_break_before=True
    if prev=='table':p.paragraph_format.space_before=Pt(6)
    prev=''
doc.save(base/'CD104.docx')
