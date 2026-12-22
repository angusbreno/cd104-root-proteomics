"""Verificação por área MS1 no tempo do MS2 da própria injeção, sem alinhamento.
Leitor específico para os mzML indexados gerados pelo ThermoRawFileParser deste estudo.
A análise é exploratória. Os limites de identificação permanecem os da busca conjunta.
"""
from collections import defaultdict
from array import array
from pathlib import Path
from bisect import bisect_left,bisect_right
import mmap,re,base64,zlib,sys,math,time,statistics
from evidencias import table,read,il

MASS=dict(zip('ARNDCEQGHILKMFPSTWYV',[71.037114,156.101111,114.042927,115.026943,103.009185,129.042593,128.058578,57.021464,137.058912,113.084064,113.084064,128.094963,131.040485,147.068414,97.052764,87.032028,101.047679,186.079313,163.063329,99.068414]))
P=1.00727646662
W=18.010565
DELTA=1.003354835
def residues(pep):
    base=0.
    if pep.startswith('['):
        base=float(pep[1:pep.index(']')])
        pep=pep[pep.index(']')+1:].lstrip('-')
    aa=re.findall(r'([A-Z])(?:\[([+-]?[\d.]+)\])?',pep)
    res=[MASS[a]+float(extra or 0) for a,extra in aa]
    res[0]+=base
    return res

def spectra(fn,want):
    t=[]; ms1=[]; ms2={}
    with open(fn,'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
        j=0
        while True:
            i=mm.find(b'<spectrum ',j)
            if i<0:break
            j=mm.find(b'</spectrum>',i)
            if j<=i:raise ValueError('Espectro truncado')
            header=mm[i:i+600]
            one=b'MS:1000511" value="1"' in header
            sid=int(re.search(rb'scan=(\d+)',header)[1])
            if not one and sid not in want:continue
            raw=mm[i:j]
            rt=60*float(re.search(rb'MS:1000016" value="([0-9.]+)" name="scan start time"[^>]+unitName="minute"',raw)[1])
            if b'defaultArrayLength="0"' in header:continue
            assert raw.count(b'MS:1000523')==2 and raw.count(b'MS:1000574')==2
            assert 0<raw.index(b'MS:1000514')<raw.index(b'MS:1000515')
            mz,it=[array('d',zlib.decompress(base64.b64decode(x))) for x in re.findall(rb'<binary>([^<]+)</binary>',raw)]
            assert len(mz)==len(it)==int(re.search(rb'defaultArrayLength="(\d+)"',header)[1])
            if one:t.append(rt);ms1.append((mz,it))
            else:ms2[sid]=(mz,it,rt)
    assert sorted(t)==t and set(ms2)==want
    return t,ms1,ms2

def peak(mz,it,x,d):
    k=bisect_left(mz,x-d)
    if k>=len(mz) or mz[k]>x+d:return 0.
    if k+1==len(mz) or mz[k+1]>x+d:return it[k]
    return max(it[k:bisect_right(mz,x+d)])

def area(t,ms1,target,z,rt):
    # Extrair a massa monoisotópica e M+1 em ±5 ppm. Delimitar o pico junto da fragmentação.
    iso=target+DELTA/z
    lo=bisect_left(t,rt-35);hi=bisect_right(t,rt+35)
    hits=[]
    for k in range(lo,hi):
        mz,it=ms1[k]
        x=peak(mz,it,target,target*5e-6)
        if x>0:hits.append((t[k],x,peak(mz,it,iso,iso*5e-6)))
    if len(hits)<3:return None
    anchor=min(range(len(hits)),key=lambda i:abs(hits[i][0]-rt))
    if abs(hits[anchor][0]-rt)>5:return None
    a=b=anchor
    while a>0 and hits[a][0]-hits[a-1][0]<=6:a-=1
    while b+1<len(hits) and hits[b+1][0]-hits[b][0]<=6:b+=1
    h=hits[a:b+1]
    if len(h)<3 or sum(y>0 for _,x,y in h)<2:return None
    sim=sum(x*y for _,x,y in h)/math.sqrt(sum(x*x for _,x,y in h)*sum(y*y for _,x,y in h))
    if sim<.7:return None
    auc=sum((j[0]-i[0])*(i[1]+j[1])*.5 for i,j in zip(h,h[1:]))
    return auc,sim,len(h),max(h,key=lambda p:p[1])[0]-rt

def check_fragments(spectrum,pep,z,rt):
    mz,it,real=spectrum
    assert abs(real-rt)<.1
    aa=residues(pep)
    found=[]
    for i in range(1,len(aa)):
        for ion,mass in [('b',sum(aa[:i])),('y',sum(aa[i:])+W)]:
            if any(peak(mz,it,P+mass/k,.5)>0 for k in range(1,min(z,3))):found.append((i,ion))
    return sum(ion=='b' for i,ion in found),sum(ion=='y' for i,ion in found),len(set(i for i,ion in found)),len(aa)-1

def process_xic(name):
    dest=Path('resultados')/name/'analise'
    qc=list(read(dest/'qc.tsv'))
    runs=[r['corrida'] for r in qc]
    byrun=defaultdict(list);groups=defaultdict(set)
    for r in read(dest/'psm_filtrados.tsv'):
        key=il(r['sequencia'])
        groups[key].add(r['grupo'])
        if r['atribuicao']=='planta' or (r['atribuicao']=='candidato_SmR1' and r['genes'] in ('nifH','nifD','nifK')):
            byrun[r['corrida']].append(r)
    values=defaultdict(dict)
    audit=[];nif=[]
    for info in qc:
        run=info['corrida']
        records=byrun[run]
        needed={int(r['scan']) for r in records if r['atribuicao']=='candidato_SmR1'}
        t,ms,ms2=spectra(Path('resultados/mzML')/info['arquivo'],needed)
        assert int(info['ms1'])-1<=len(t)<=int(info['ms1'])
        used=set()
        for r in records:
            plain=il(r['sequencia']);pep=r['peptidoforma'];z=int(r['carga']);rt=float(r['rt_min'])*60
            target=P+(sum(residues(pep))+W)/z
            k=(r['grupo'],plain,pep+'/'+str(z))
            bacterial=r['atribuicao']=='candidato_SmR1'
            if not bacterial and (len(groups[plain])>1 or k in used):continue
            # Usamos o primeiro espectro na ordem da lista do Sage para cada forma e carga.
            used.add(k)
            result=area(t,ms,target,z,rt)
            if result and not bacterial:values[k][run]=result[0]
            row=[run,r['biologica'],r['scan'],*k,round(target,6),r['rt_min'],*(result or ['NA']*4)]
            if bacterial:
                extra=check_fragments(ms2[int(r['scan'])],pep,z,rt)
                nif.append([r['genes'],*row,r['q_psm'],r['q_peptideo'],r['q_conjunto'],*extra])
            else:audit.append(row)
        del ms
        print(time.strftime('%H:%M:%S'),name,run,len(used),'formas e cargas',len(needed),'espectros de nitrogenase',flush=True)
    header=['corrida','biologica','scan','grupo','sequencia_IL','forma_carga','mz_teorico','rt_min','area','cosseno_M_M1','pontos','apice_menos_ms2_s']
    table(dest/'auditoria_local.tsv',header,audit)
    table(dest/'nitrogenase_espectros.tsv',['gene',*header,'q_psm','q_peptideo','q_conjunto','b_compativeis','y_compativeis','ligacoes_cobertas','ligacoes_possiveis'],nif)
    table(dest/'lfq_local.tsv',['grupo','sequencia_IL','peptidoforma',*runs],
          ([*k,*[values[k].get(run,'NA') for run in runs]] for k in sorted(values)))
if __name__=='__main__':
    for name in sys.argv[1:]:process_xic(name)
