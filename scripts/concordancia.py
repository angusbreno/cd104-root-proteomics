"""Comparar três quantificações dos mesmos dados, sem selecionar sinais por uma única estratégia."""
from collections import defaultdict
from itertools import combinations
from statistics import mean,median
from pathlib import Path
import json
from evidencias import read,table

def concordance(name):
    root=Path('resultados')/name/'analise'
    strategies=['local','direta','alinhada']
    contrasts=['SN_A_vs_CN_B','SNI_C_vs_SN_A','SNI_C_vs_CN_B']
    comp=[{(r['grupo'],r['contraste']):r for r in read(root/s/'comparacoes.tsv')} for s in strategies]
    checks=[{(r['grupo'],r['contraste']):r for r in read(root/s/'robustez.tsv')} for s in strategies]
    shared=set.intersection(*(set(x) for x in comp))
    output=[];common=defaultdict(set);totals={}
    for cc in contrasts:
        cand=[k for k in shared if k[1]==cc]
        for k in cand:
            val=[float(x[k]['log2FC']) for x in comp]
            qs=[float(x[k]['q_BH_conjunto']) for x in comp]
            stable=all(x[k]['mesmo_sentido_tempo']=='TRUE' and x[k]['mesmo_sentido_sem_uma']=='TRUE' for x in checks)
            agree=min(val)>0 or max(val)<0
            pass_all=agree and max(qs)<.05
            if pass_all:common[cc].add(k[0])
            output.append([k[0],comp[0][k]['descricao'],cc,*val,*qs,agree,pass_all,stable])
        totals[cc]={'testaveis_nas_tres':len(cand),'mesmo_sinal_e_tres_q':len(common[cc]),
             'aumentaram':sum(float(comp[0][g,cc]['log2FC'])>0 for g in common[cc]),
             'estaveis':sum(r[-2] and r[-1] for r in output if r[2]==cc)}
    output.sort(key=lambda r:(r[2],not r[-2],max(r[6:9]),r[0]))
    head=['grupo','descricao','contraste']+['log2FC_'+s for s in strategies]+['q_'+s for s in strategies]+['mesmo_sentido','tres_q_menores_005_e_mesmo_sentido','estavel_tempo_e_retirada']
    table(root/'concordancia.tsv',head,output)
    table(root/'concordantes.tsv',head,(r for r in output if r[-2]))
    AB,CA,CB=contrasts
    close=[]
    for g in sorted(common[AB]&common[CA]):
        if all(abs(float(x[g,CB]['log2FC']))<abs(float(x[g,AB]['log2FC'])) for x in comp):
            close.append(g)
    totals['aproximacao_concordante']=len(close)
    table(root/'aproximacao_concordante.tsv',head,(r for r in output if r[0] in close))
    sampleids={k:sorted({r['biologica'] for r in read(root/'qc.tsv') if r['biologica'][0]==k}) for k in 'ABC'}
    matrices=[{r['grupo']:r for r in read(root/s/'abundancia_relativa_log2.tsv') if r['teste']=='TRUE' and all(r[col]!='NA' for ls in sampleids.values() for col in ls)} for s in strategies]
    items=sorted(set.intersection(*(set(x) for x in matrices)))
    totals['conjuntos_completos_em_comum']=len(items)
    for st,mat in zip(strategies,matrices):
        def calc(a,b):
            def sq(ids,k):return mean([(float(mat[k][i])-float(mat[k][j]))**2 for i,j in ids])
            def inside(c,k):return sq(list(combinations(sampleids[c],2)),k)
            pairs=[(i,j) for i in sampleids[a] for j in sampleids[b]]
            net=mean([sq(pairs,k)-.5*(inside(a,k)+inside(b,k)) for k in items])
            return round(net,5)
        totals[st]={cc:calc(*cc) for cc in ['AB','AC','BC']}
    (root/'concordancia.json').write_text(json.dumps(totals,ensure_ascii=False,indent=2)+'\n')
    print(name,totals)
if __name__=='__main__':
    for name in ('sage','ampliado'):concordance(name)
