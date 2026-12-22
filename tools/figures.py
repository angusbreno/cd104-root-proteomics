"""Rebuild manuscript graphics from the released sample identifiers and values."""
import csv, collections, statistics, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
base=Path(__file__).resolve().parents[1]
def data(file):
    with (base/file).open(encoding='utf8') as f:return list(csv.DictReader(f,delimiter='\t'))
ink='#132F43';gray='#435965';line='#D9E3E7'
colors={'B':'#205B98','A':'#AD4B15','C':'#006855'}
def new(h):
    global im,draw
    im=Image.new('RGB',(1800,h),'white')
    draw=ImageDraw.Draw(im)
def label(x,y,t,size=36,c=ink,b=False,a='mm'):
    font=os.getenv('PLOT_FONT_BOLD' if b else 'PLOT_FONT')
    if not font:
        font='/System/Library/Fonts/Supplemental/Arial'+(' Bold' if b else '')+'.ttf'
        if not Path(font).exists():font='DejaVuSans'+('-Bold' if b else '')+'.ttf'
    draw.text((x,y),t,fill=c,anchor=a,font=ImageFont.truetype(font,size))
def save(name):im.save(base/'manuscript'/name,dpi=(300,300))
new(540)
runs=data('metadata/runs.tsv')
ions=data('resultados/validacao/intersecao_nif.tsv')
counts=collections.Counter((r['gene'],r['corrida']) for r in ions)
label(7,42,'Acquisition order',38,ink,True,'lm')
label(1780,42,'One column per injection',34,gray,False,'rm')
for j,r in enumerate(runs):
    x=235+88*j
    c=colors[r['sample'][0]]
    label(x,115,r['sample'],34,c,True)
    label(x,163,'#'+r['technical_replicate'],30,gray)
    draw.rectangle((x-40,195,x+40,206),fill=c)
    for i,g in enumerate(['nifH','nifD','nifK']):
        y=266+104*i
        if not j:label(7,y,'Nif'+g[-1],39,ink,True,'lm')
        n=counts[g,r['run']]
        if n:
            draw.ellipse((x-37,y-37,x+37,y+37),fill=c)
            label(x,y,str(n),34,'white',True)
        else:label(x,y,'0',34,gray)
assert sum(counts.values())==139
save('figure-1.png')
new(790)
targets=[r for r in data('resultados/funcional/perfil_c.tsv') if r['Método']=='local' and r['ID'] in ['T0349','T2399']]
label(5,41,'Relative abundance (log base 2)',36,gray,False,'lm')
for i,r in enumerate(targets):
    x0=120+865*i
    label(x0+375,111,r['Descrição'],42,ink,True)
    for v in [-.5,0,.5,1]:
        y=494-297*v
        draw.line((x0,y,x0+760,y),fill=line if v else '#879EAA',width=3)
        label(x0-18,y,f'{v:.1f}',33,gray,False,'rm')
    for j,g in enumerate(['B1 B3 B4','A1 A3 A4','C1 C2 C4']):
        mid=x0+128+j*255
        pts=[float(r['log2 '+s]) for s in g.split()]
        c=colors[g[0]]
        for k,(s,v) in enumerate(zip(g.split(),pts)):
            x=mid+65*(k-1);y=494-297*v
            draw.ellipse((x-17,y-17,x+17,y+17),fill=c)
            label(x,698,s,32,c,True)
        label(mid,763,['N supplied','N omitted','N omitted + SmR1'][j],27,c,True)
assert len(targets)==2
save('figure-2.png')
