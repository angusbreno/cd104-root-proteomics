"""Compara mesmas sequências e scans nas duas buscas, e avalia a sensibilidade de dois termos destacados após análise."""
import csv,json,math
from pathlib import Path
from collections import defaultdict
from statistics import mean,median
from itertools import combinations
P=Path('resultados/apresentacao');D=Path('resultados/funcional')
def rd(p):return csv.DictReader(open(p),delimiter='\t')
def write(n,h,r):
    with (D/(n+'.tsv')).open('w')as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(h);w.writerows(r)
info={x['Acesso']:x for x in rd(P/'ampliado_unico_proteinas.tsv')}
uniq={(r['Acesso'],r['Sequência IL']) for r in rd(P/'ampliado_unico_sequencias.tsv')}
aa=['D8IZK5','D8IZK3','D8IZK4','D8J142','D8ITX3','D8ITX4','D8IS53','D8IQP1','D8IV46','D8IVY4','D8J0D0','D8J0D1','D8IVG2','D8IRZ2','D8IT11']
def enzyme(db):
    return {(r['grupo'],r['corrida'],r['scan'],r['sequencia'].replace('I','L')) for r in rd(Path('resultados')/db/'analise/psm_filtrados.tsv') if r['grupo'] in aa and r['atribuicao']=='candidato_SmR1' and (r['grupo'],r['sequencia'].replace('I','L')) in uniq}
same=enzyme('ampliado')&enzyme('sage')
bx=[]
for a in aa:
    x=[r for r in sorted(same) if r[0]==a]
    bx.append([a,info[a]['Gene'],int(info[a]['Únicos']),len(x),len({e[3]for e in x}),*[len({e[3]for e in x if e[1].split('_')[0]==b})for b in ['C1','C2','C4']],len([e for e in x if not e[1].startswith('C')])])
    print(*bx[-1])
write('bacteria_duas_buscas',['Acesso','Gene','Únicos na ampliada','Espectros comuns','Únicos em comum','C1','C2','C4','Espectros comuns em A ou B'],bx)
write('bacteria_espectros',['Acesso','Injeção','Scan','Sequência IL'],sorted(same))
profiles={r['Acesso']:{k:float(r[k]) for k in ('B1','B3','B4','A1','A3','A4','C1','C2','C4') if r[k]}for r in rd(P/'ampliado_unico_relativas.tsv')}
tests=list(rd(D/'enriquecimento.tsv'))
stab=[]
for k,par in [('GO:0005975','C_A'),('GO:0006979','A_B')]:
    r=next(t for t in tests if t['Código']==k and t['Par']==par and t['Direção']=='maior')
    first,second=par.split('_')
    for mode in ['Todas','Dois ou mais únicos','Nove medidas','Nove medidas e dois únicos']:
        ids=[a for a in r['Todas na categoria'].split(', ') if ('únicos' not in mode or int(info[a]['Únicos'])>=2) and ('Nove' not in mode or len(profiles[a])==9)]
        samples=sorted({b for a in ids for b in profiles[a]if b[0] in par})
        grp={b for b in samples if b[0]==first}
        def stat(g1,g2):
            return median([mean(profiles[a][b] for b in sorted(g1) if b in profiles[a])-mean(profiles[a][b] for b in sorted(g2) if b in profiles[a]) for a in ids])
        s2=set(samples)-grp;v=stat(grp,s2)
        loo=[stat(grp-{b},s2-{b})for b in samples]
        # Permutações somente quando as seis observações existem para todos os membros.
        p=None
        if all(set(samples)<=profiles[a].keys() for a in ids):
            vals=[stat(set(g),set(samples)-set(g))for g in combinations(samples,3)]
            p=sum(abs(x)>=abs(v)-1e-10 for x in vals)/len(vals)
        out=[par,k,mode,len(ids),len(set(ids)&set(r['Alteradas na categoria'].split(', '))),2**v,2**min(loo),2**max(loo),p]
        print(out);stab.append(out)
write('sensibilidade',['Par','Termo','Filtro','Total','Maiores com q < 0,05 no modelo original','Mediana das razões em log2, reconvertida','Mínimo retirando uma amostra','Máximo retirando uma amostra','p bilateral descritivo, 20 permutações'],stab)

