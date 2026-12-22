"""Testes de sobre-representação exploratórios. Fundo fixo das 187 proteínas vegetais elegíveis."""
from pathlib import Path
from math import comb
from statistics import median
from collections import defaultdict,Counter
import csv,json,sys
D=Path('resultados/funcional')
def read(p):return csv.DictReader(p.open(),delimiter='\t')
d=json.loads((D/'portal.json').read_text());db=d['r']
names={x['Acesso']:x['Nome']for x in read(D/'acessos.tsv')}
pairs=defaultdict(dict)
for x in read(Path('resultados/apresentacao/ampliado_unico_contrastes.tsv')):
    pairs[x['par']][x['Acesso']]=[float(x['log2FC']),float(x['q'])]
U=set(pairs['C_A']);N=len(U);assert N==187 and all(set(x)==U for x in pairs.values())
terms=defaultdict(set)
for a in sorted(U):
    for i in (0,1,2,3,4,5,7):
        for k in db[a][i]:terms[i,k].add(a)
tests=[]
for (i,k),s in sorted(terms.items()):
    n=len(s)
    if n<5 or n>N-5:continue
    for par in ('A_B','C_A','C_B'):
        for sign in (1,-1):
            grp={a for a,(fc,q) in pairs[par].items() if fc*sign>0 and q<.05}
            M=len(grp); v=len(grp&s)
            p=sum(comb(n,j)*comb(N-n,M-j) for j in range(v,min(n,M)+1))/comb(N,M)
            tests.append([par,'maior' if sign>0 else 'menor',('MF','BP','CC','Slim MF','Slim BP','Slim CC','KO','Via')[i],k,d['pt'].get(k,d['names'][k]),N,M,n,v,p,0,median(pairs[par][a][0]for a in s),', '.join(sorted(s&grp)),', '.join(sorted(s))])
tests.sort(key=lambda r:r[9]);q=1.
for j,r in reversed(list(enumerate(tests,1))):
    q=min(q,r[9]*len(tests)/j);r[10]=q
print(len(tests),'testes',sum(x[10]<.05 for x in tests),'q<0,05')
for r in tests[:12]:print(*r[:5],r[6:9],round(r[10],6),round(r[11],3))
def write(name,keys,rows):
    with (D/name).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(keys);w.writerows(rows)
write('enriquecimento.tsv',['Par','Direção','Eixo','Código','Grupo','Fundo','Alteradas na direção','Total na categoria','Interseção','p','q BH geral','Mediana log2FC na categoria','Alteradas na categoria','Todas na categoria'],tests)
for par,p in pairs.items():
    print(par,[(a,round(2**y,2),round(q,4)) for a,(y,q) in p.items()if a in ['A0A3B6DFG8','A0A3B5ZPT1']])
rows=[]
for a in sorted(U):
    (ab,qab),(ca,qca),(cb,qcb)=[pairs[p][a]for p in ('A_B','C_A','C_B')]
    t='Outro'
    if qca<.05 and qcb<.05 and ca*cb>0:t='C acima de ambos' if ca>0 else 'C abaixo de ambos'
    elif qca<.05 and qab<.05 and ab*ca<0 and abs(cb)<abs(ab):t='C mais perto de B'
    rows.append([a,names[a],t,ab,qab,ca,qca,cb,qcb])
print(Counter(x[2]for x in rows))
write('padroes.tsv',['Acesso','Proteína','Padrão','log2 A/B','q A/B','log2 C/A','q C/A','log2 C/B','q C/B'],rows)
for val in ['C acima de ambos','C abaixo de ambos','C mais perto de B']:
    print(val,[(x[0],x[1][:25])for x in rows if x[2]==val][:16])

