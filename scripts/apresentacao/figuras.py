from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from pathlib import Path
from collections import Counter
import math,json,statistics as st
D=Path('resultados/apresentacao')
O=Path('docs/downloads')
T=Path('.cache/figuras')
d=json.loads((D/'ampliado_final.json').read_text())
for face,name in [('Regular','Arial'),('Strong','Arial Bold'),('Italic','Arial Italic')]:
    pdfmetrics.registerFont(TTFont(face,'/System/Library/Fonts/Supplemental/'+name+'.ttf'))
titles={'B':'Somente B','A':'Somente A','C':'Somente C','B+A':'B e A, sem C','B+C':'B e C, sem A','A+C':'A e C, sem B','B+A+C':'B, A e C'}
trt={'B':'Com N','A':'Sem N','C':'Sem N + SmR1'}
ink='#142F43';dim='#486176';line='#D8E3E9';white='#FFFFFF';mist='#F1F6F8'
col={'B':'#2167AB','A':'#AD5312','C':'#007868'}
W=1000;H=708
def doc(fn,title):
    global c
    c=canvas.Canvas(str(fn),pagesize=(W,H),pageCompression=1)
    c.setTitle(title);c.setAuthor('Projeto CD104')
def text(x,y,s,sz=12,fg=ink,b=False,align='l',w=None):
    f='Strong' if b else 'Regular'
    if w is not None:
        sz=min(sz,w/max(1,pdfmetrics.stringWidth(str(s),f,sz))*sz)
    c.setFillColor(HexColor(fg));c.setFont(f,sz)
    {'l':c.drawString,'m':c.drawCentredString,'r':c.drawRightString}[align](x,H-y,str(s))
def rect(x,y,w,h,color):
    c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def rule(x,y,x2,y2,color=line,width=.8):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width);c.line(x,H-y,x2,H-y2)
def circ(x,y,r,color,alpha=1,stroke=None):
    c.saveState();c.setFillColor(HexColor(color));c.setFillAlpha(alpha)
    if stroke:c.setStrokeColor(HexColor(stroke));c.setLineWidth(1.65)
    c.circle(x,H-y,r,fill=1,stroke=bool(stroke));c.restoreState()
def dest(n):return 'pagina_'+n.replace('+','')
def link(key,x,y,w,h):c.linkRect('',dest(key),(x,H-y-h,x+w,H-y),relative=0,thickness=0)
def head(label,title,sub):
    rect(40,29,17,4,col['B']);rect(60,29,17,4,col['A']);rect(80,29,17,4,col['C'])
    text(108,35,'TRIGO CD104     /     RAÍZES AOS 21 DIAS',10,dim,True)
    text(960,35,label,10,dim,True,'r')
    text(40,75,title,29,ink,True)
    text(41,99,sub,13,dim)
    rule(40,117,960,117)
def foot(s,num):
    rule(40,661,960,661);text(40,682,s,10.7,dim,w=845);text(960,682,num,11,ink,True,'r');c.showPage()
def mark(x,y,k):
    if k=='B':circ(x,y,6,col[k])
    elif k=='A':rect(x-5.5,y-5.5,11,11,col[k])
    else:
        p=c.beginPath();p.moveTo(x,H-y+7);p.lineTo(x+7,H-y-5);p.lineTo(x-7,H-y-5);p.close()
        c.setFillColor(HexColor(col[k]));c.drawPath(p,fill=1,stroke=0)
def venn(limit,click=False):
    v=d['venn']['Planta'+str(limit)];n=sum(v.values())-v['Fora']
    label='MÍNIMO DE '+str(limit)+' EM 3 RÉPLICAS'
    head('DETECÇÃO    /    '+label,'Proteínas vegetais nos três tratamentos',
         f'{n} acessos com pelo menos um peptídeo único em '+('duas ou três réplicas biológicas.' if limit==2 else 'uma ou mais réplicas biológicas.'))
    if click:c.bookmarkPage(dest('inicio'));c.addOutlineEntry('Diagrama de Venn',dest('inicio'))
    coords={'B':(226,310),'A':(400,310),'C':(313,460)}
    for k,(x,y) in coords.items():circ(x,y,151,col[k],.145,col[k])
    points={'B':(160,283),'A':(466,283),'C':(313,527),'B+A':(313,254),'B+C':(215,415),'A+C':(411,415),'B+A+C':(313,363)}
    for k,(x,y) in points.items():
        text(x,y-10,k.replace('+',' + '),10.7,col.get(k,dim),True,'m')
        text(x,y+20,v[k],28 if len(k)>4 else 25,ink,True,'m')
        if click:link(k,x-43,y-28,86,56)
    rule(606,151,606,622)
    text(642,174,'Detecções por tratamento',17,ink,True)
    for j,k in enumerate('BAC'):
        y=219+j*61
        mark(651,y-6,k);text(669,y,k+'   '+trt[k],15,col[k],True)
        text(935,y,sum(v[key] for key in titles if k in key),19,ink,True,'r')
        rule(642,y+20,936,y+20)
    text(642,417,'Como ler as interseções',16,ink,True)
    text(642,449,'O centro reúne as proteínas que atingiram',13,dim)
    text(642,469,'o critério nos três tratamentos. Cada região',13,dim)
    text(642,489,'lateral em comum exclui o terceiro grupo.',13,dim)
    if click:
        text(642,537,'Clique em um número do diagrama',13,col['B'],True)
        text(642,557,'para abrir a lista de proteínas.',13,col['B'],True)
    else:
        text(642,537,'As identidades estão na folha Venn',13,ink,True)
        text(642,557,'e no índice por região.',13,ink,True)
    text(642,602,'Bactéria e contaminantes fora da contagem.',11.7,dim,w=304)
    foot('Os círculos são esquemáticos. Não atingir o critério de detecção não prova ausência da proteína.','Venn' if click else ('01' if limit==2 else '05'))
def lists():
    for k in d['ordem'][:-1]:
        rows=[x for x in d['identidades'] if x[0]==k]
        for start in range(0,len(rows),19):
            if start==0:
                c.bookmarkPage(dest(k));c.addOutlineEntry(titles[k]+'  ('+str(len(rows))+')',dest(k))
            head('ÍNDICE POR REGIÃO    /    '+k.replace('+',' + '),titles[k]+'    /    '+str(len(rows))+' proteínas',
                 'Acesso e anotação da referência vegetal. As colunas B, A e C contam réplicas com peptídeo único, de um total de três.')
            rect(40,136,920,25,mist)
            for x,label in [(51,'UniProt'),(167,'Proteína'),(638,'Gene'),(765,'Únicos'),(830,'Cobertura'),(874,'B'),(911,'A'),(947,'C')]:
                text(x,153,label,10.7,col.get(label,ink),True,'r' if x>710 else 'l')
            for j,r in enumerate(rows[start:start+19]):
                y=179+23*j
                text(51,y,r[2],11.1,col['B'],True);c.linkURL('https://www.uniprot.org/uniprotkb/'+r[2]+'/entry',(50,H-y-2,151,H-y+12),relative=0,thickness=0)
                text(167,y,r[3],10.8,ink,w=458)
                text(638,y,r[4] or '—',10.3,dim,w=85)
                text(765,y,r[5],11,ink,True,'r');text(830,y,('%0.1f%%'%(100*r[9])).replace('.',','),10.8,dim,False,'r')
                for i,t in enumerate('BAC'):text(874+37*i,y,r[6+i],11,col[t],True,'r')
                rule(40,y+7,960,y+7,line,.45)
            text(40,633,'Voltar ao diagrama de Venn',12.5,col['B'],True);link('inicio',35,614,206,28)
            text(960,633,f'{start+1} a {min(len(rows),start+19)} de {len(rows)}',11.5,dim,False,'r')
            foot('Únicos conta as sequências exclusivas no estudo. O acesso abre o UniProt. A cobertura inclui os peptídeos compartilhados.',k)
def color(z):
    low=(23,92,151);mid=(249,248,243);high=(183,63,23)
    x=min(1,abs(z)/2);e=low if z<0 else high
    return '#'+''.join('%02x'%round(a*(1-x)+b*x) for a,b in zip(mid,e))
def heat(rows,allrows=False,page=0):
    title='Perfis das 24 proteínas com maior variação' if not allrows else 'Perfis completos das proteínas vegetais'
    head('MAPA DE CALOR    /    9 AMOSTRAS',title,
         'Cada linha compara a mesma proteína nas nove amostras. A cor mostra a distância da média da linha, em desvios-padrão.')
    L=467;dx=53;gap=8
    for i,k in enumerate('BAC'):
        x=L+i*(3*dx+gap);text(x+79,142,k+'    '+trt[k],12.5,col[k],True,'m');rect(x,149,3*dx-2,3,col[k])
    samples=['B1','B3','B4','A1','A3','A4','C1','C2','C4']
    for j,k in enumerate(samples):text(L+dx*j+(j//3)*gap+25.5,168,k,11,col[k[0]],True,'m')
    text(40,168,'UniProt',11,dim,True);text(144,168,'Proteína de referência',11,dim,True)
    for i,r in enumerate(rows):
        y=176+18*i
        text(40,y+12.6,r[0],10.5,ink,True)
        desc=r[2]
        if len(desc)>61:desc=desc[:61].rsplit(' ',1)[0]+'…'
        text(144,y+12.6,desc,10.6,ink,w=310)
        for j,v in enumerate(r[3:]):rect(L+dx*j+(j//3)*gap,y,dx-1.3,16.8,color(v))
    for j in range(101):rect(596+2.2*j,630,2.3,9,color(-2+j*.04))
    text(586,639,'−2',11,dim,True,'r');text(706,625,'0',10,dim,True,'m');text(831,639,'+2',11,dim,True)
    text(559,639,'Menor',11,dim,False,'r');text(858,639,'Maior',11,dim)
    text(40,638,'B1 a C4 representam réplicas biológicas independentes.',11,dim)
    foot('Perfis em log2, sem imputação. Escala de cor limitada a ±2. '+('As linhas foram ordenadas por acesso.' if allrows else 'Seleção pelo desvio-padrão entre 139 perfis completos, sem filtro de significância.'),str(page) if allrows else '02')
def pca():
    head('COMPONENTES PRINCIPAIS    /    139 PROTEÍNAS','Semelhança entre as nove amostras','Cada ponto representa uma amostra biológica. As duas medições técnicas foram combinadas antes da análise.')
    px=lambda v:100+(v+4)*51;py=lambda v:383-v*47
    for x in range(-4,7,2):
        rule(px(x),150,px(x),612,'#A4B7C4' if not x else line);text(px(x),630,str(x),11,dim,False,'m')
    for y in range(-4,5,2):
        rule(100,py(y),610,py(y),'#A4B7C4' if not y else line);text(86,py(y)+4,str(y),11,dim,False,'r')
    text(355,649,'Componente 1  (42,3%)',12,ink,True,'m')
    c.saveState();c.translate(56,H-383);c.rotate(90);c.setFillColor(HexColor(ink));c.setFont('Strong',12);c.drawCentredString(0,0,'Componente 2  (31,2%)');c.restoreState()
    offsets={'B1':(12,12),'B3':(-13,-10),'B4':(12,-10),'A1':(12,4),'A3':(-13,-5),'A4':(-13,13),'C1':(-12,-7),'C2':(13,1),'C4':(-13,14)}
    for b,x,y,u,v in d['pca']:
        mark(px(x),py(y),b[0]);a,j=offsets[b]
        text(px(x)+a,py(y)+j,b,12,col[b[0]],True,'l' if a>0 else 'r')
    text(666,209,'Tratamentos',16,ink,True)
    for j,k in enumerate('BAC'):
        mark(676,245+39*j,k);text(696,250+39*j,k+'    '+trt[k],14,col[k],True)
    rule(666,360,955,360)
    text(666,419,'73,5%',34,ink,True)
    text(666,447,'da variação total está representada',13,dim)
    text(666,467,'pelos dois componentes.',13,dim)
    text(666,527,'As injeções de C ocorreram primeiro.',12,ink,True)
    text(666,548,'A ordem de medição pode influenciar',12,dim)
    text(666,568,'a separação dos tratamentos.',12,dim)
    foot('Proteínas vegetais com perfil completo. PCA de abundâncias relativas em log2, centradas por proteína, sem dividir pelo desvio-padrão.','03')
def volcano():
    head('ABUNDÂNCIA DIFERENCIAL    /    187 PROTEÍNAS','Três comparações de abundância','Cada ponto representa uma proteína vegetal. Valores à direita indicam maior abundância no primeiro tratamento de cada par.')
    for j,pair in enumerate(['A / B','C / A','C / B']):
        r=[x for x in d['contrastes'] if x[2]==pair]
        lo=[x for x in r if x[7]<.05 and x[3]<0];hi=[x for x in r if x[7]<.05 and x[3]>0]
        x0=75+j*303;xx=lambda v:x0+(v+3)*43.5;yy=lambda v:524-65*v
        text(x0+130,161,pair,21,ink,True,'m');text(x0+130,182,['Sem N vs. com N','Inoculado vs. sem N','Inoculado vs. com N'][j],12,dim,False,'m')
        for y in [0,1,2,3,4]:
            rule(x0,yy(y),x0+261,yy(y))
            if j==0:text(x0-10,yy(y)+3,y,10,dim,False,'r')
        rule(xx(0),yy(4.6),xx(0),yy(0),'#9DB1BC')
        for x in [-3,-2,-1,0,1,2,3]:text(xx(x),542,str(x),10,dim,False,'m')
        c.setDash(3,3);rule(x0,yy(-math.log10(.05)),x0+261,yy(-math.log10(.05)),dim,.9);c.setDash()
        for z in sorted(r,key=lambda x:-x[7]):
            clr=('#235E99' if z[3]<0 else '#BD4821') if z[7]<.05 else '#AABCC8'
            circ(xx(z[3]),yy(-math.log10(z[7])),2.65 if z[7]<.05 else 2.1,clr,.83)
        text(x0+130,567,'log2 da razão',11.5,dim,False,'m')
        text(x0+55,610,str(len(lo))+' menores',13,'#235E99',True,'m')
        text(x0+198,610,str(len(hi))+' maiores',13,'#A83E1E',True,'m')
    text(41,207,'−log10(q)',10.5,dim,True)
    text(501,641,'A linha tracejada marca q = 0,05. Os pontos cinza não atingiram esse critério.',12,dim,False,'m')
    foot('Modelo com três condições independentes. Correção de Benjamini–Hochberg para os 561 testes de pares. Valores disponíveis na folha Contrastes.','04')
def render():
    doc(O/'Figuras_CD104.pdf','Raízes de trigo CD104 | Comparação dos tratamentos')
    venn(2);heat(d['mapa']);pca();volcano();venn(1);c.save()
    doc(O/'Venn_com_identidades.pdf','Índice de proteínas por região do Venn')
    venn(2,True);lists();c.save()
    doc(O/'Mapa_completo.pdf','Perfis completos das 139 proteínas vegetais')
    dat=sorted([[a,g,n,*[(v-st.mean(vals))/st.stdev(vals) for v in vals]] for a,g,n,*vals in d['relativas'] if a in {r[2] for r in d['identidades']} and None not in vals and st.stdev(vals)>0])
    assert len(dat)==139
    for i in range(0,len(dat),24):heat(dat[i:i+24],True,i//24+1)
    c.save()
if __name__=='__main__':render()
