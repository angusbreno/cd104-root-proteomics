"""Audita concordância da nitrogenase entre buscas nos mesmos espectros."""
from pathlib import Path
import json,statistics
from collections import defaultdict
from evidencias import read,table,il
from buscar import fasta

def main():
    names=('sage','ampliado')
    roots=[Path('resultados')/k/'analise' for k in names]
    rows=[list(read(root/'nitrogenase_espectros.tsv')) for root in roots]
    allowed={r["sequencia_IL"] for l in rows for r in l}
    sm={h.split('|')[1]:il(s) for h,s in fasta(Path('bancos/SmR1.fasta'))}
    plant=il('#'.join(s for h,s in fasta(Path('bancos/contraprova/busca_ampliada.fasta')) if ' OX=757424 ' not in h))
    matches={p:[k for k,v in sm.items() if p in v] for p in allowed}
    ids={'nifH':'D8IZK5','nifD':'D8IZK4','nifK':'D8IZK3'}
    found={}
    for g,acc in ids.items():
        found[g]={}
        sets=[]
        for name,ls in zip(names,rows):
            q=[x for x in ls if x['gene']==g]
            S={(x['corrida'],x['scan'],x['sequencia_IL']) for x in q}
            assert len(S)==len(q)
            sets.append(S)
            found[g][name]={'espectros':len(S),'sequencias':len({x[2] for x in S}),'corridas':len({x[0] for x in S}),
                'area_com_isotopo':sum(x['area']!='NA' for x in q)}
        same=sets[0]&sets[1]
        uniq={s for s in same if matches[s[2]]==[acc] and s[2] not in plant}
        def clean(x):
            return x['area']!='NA' and int(x['b_compativeis'])>=1 and int(x['y_compativeis'])>=1 and int(x['ligacoes_cobertas'])>=.6*int(x['ligacoes_possiveis'])
        strong=uniq.intersection(*[{(x['corrida'],x['scan'],x['sequencia_IL']) for x in ls if x['gene']==g and clean(x)} for ls in rows])
        found[g]['mesmo_scan_e_sequencia']=len(same)
        found[g]['exclusivos_nas_referencias']=len(uniq)
        found[g]['concordantes_com_isotopo_e_fragmentacao']=len(strong)
        found[g]['sequencias_concordantes']=len({x[2] for x in strong})
        found[g]['sequencias_por_biologica']={b:len({s[2] for s in strong if s[0].split('_')[0]==b})
                for b in sorted(set(q['biologica'] for q in read(roots[0]/'qc.tsv')))}
        found[g]['sequencias_por_injecao']={c:len({s[2] for s in strong if s[0]==c}) for c in sorted(set(q['corrida'] for q in read(roots[0]/'qc.tsv')))}
    out=Path('resultados')
    (out/'nitrogenase_concordancia.json').write_text(json.dumps(found,indent=2,ensure_ascii=False)+'\n')
    table(out/'nitrogenase_sequencias.tsv',['sequencia_IL','acessos_SmR1','tambem_em_planta_ou_contaminante','espectros_revisado','espectros_ampliado','espectros_em_comum'],(
        [p,','.join(matches[p]),p in plant,*[len(s) for s in ss],len(ss[0]&ss[1])] for p in sorted(allowed)
        for ss in [[{(r['corrida'],r['scan']) for r in ls if r['sequencia_IL']==p} for ls in rows]]))
    for g,x in found.items():print(g,x['mesmo_scan_e_sequencia'],x['exclusivos_nas_referencias'],x['concordantes_com_isotopo_e_fragmentacao'],x['sequencias_concordantes'],x['sequencias_por_biologica'])
if __name__=='__main__':main()
