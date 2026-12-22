"""Reúne números auditáveis das duas estratégias sem misturar listas ou recalibrar os limiares."""
from pathlib import Path
import statistics, re, json, sys
from collections import Counter, defaultdict
from evidencias import read, table, il
from buscar import fasta

CONDITIONS=['CN_B','SN_A','SNI_C']
AB,AC,BC="SN_A_vs_CN_B","SNI_C_vs_SN_A","SNI_C_vs_CN_B"

def summary(name):
    root=Path('resultados')/name/'analise'
    qc=list(read(root/'qc.tsv'))
    assert len(qc)==18 and len(set(r['biologica'] for r in qc))==9
    assert all(int(r['total'])==sum(int(r[k]) for k in ['planta','contaminante','compartilhado','tambem_no_trigo','candidato_SmR1']) for r in qc)
    out={}
    def counts(q):
        x={k:sum(int(r[k]) for r in q) for k in ['ms1','ms2','psm','total','planta','contaminante','compartilhado','tambem_no_trigo','candidato_SmR1']}
        x['porcentagem']=round(100*x['total']/x['ms2'],3)
        return x
    out['global']=counts(qc)
    out['condicoes']={c:counts([x for x in qc if x['condicao']==c]) for c in CONDITIONS}
    assert sum(1 for _ in read(root/'psm_filtrados.tsv'))==out['global']['total']
    seqs=defaultdict(set)
    ids=defaultdict(set)
    for row in read(root/'psm_filtrados.tsv'):
        seqs[row['atribuicao']].add(il(row['sequencia']))
        ids[row['atribuicao']].add(row['grupo'])
    out['sequencias_distintas_IL']={k:len(v) for k,v in seqs.items()}
    out['conjuntos']={k:len(v) for k,v in ids.items()}
    # Sinal com mais de uma sequência por réplica, sem usar picos transferidos.
    cand={r['acesso']:r for r in read(root/'candidatos_SmR1.tsv')}
    out['bacteria']={}
    for c in CONDITIONS:
        other=set(CONDITIONS)-{c}
        strong=[r for r in cand.values() if int(r['bio_com_2_peptideos_'+c])>=2]
        single=[r['acesso'] for r in strong if all(int(r['bio_'+g])==0 for g in other)]
        out['bacteria'][c]={'repetidos':len(strong),'so_neste_grupo':len(single),'acessos':single}
    out['nitrogenase']={r['gene']:int(r['psms_especificos']) for r in read(root/'nitrogenase.tsv')}
    assert set(out['nitrogenase'])=={'nifK','nifD','nifH'}
    rows=[]
    for h,s in fasta(Path('bancos/SmR1.fasta')):
        g=re.search(r' GN=(nif\w+) ',h,re.I)
        if not g:continue
        acc=h.split('|')[1]
        r=cand.get(acc,{})
        rows.append([acc,g[1],h.split(' OS=')[0].split(' ',1)[1],*[r.get(k,0) for k in ['psms_totais','psms_especificos']+['bio_'+c for c in CONDITIONS]+['bio_com_2_peptideos_'+c for c in CONDITIONS]]])
    table(root/'painel_nif.tsv',['acesso','gene','descricao','psms_totais','psms_especificos']+['bio_'+c for c in CONDITIONS]+['bio_com_2_peptideos_'+c for c in CONDITIONS],rows)
    for approach in ['direta','alinhada','local']:
        dest=root/approach
        paired=list(read(dest/'replicas_tecnicas.tsv'))
        cors=[float(x['pearson']) for x in paired if x['pearson']!='NA']
        glob=list(read(dest/'global.tsv'))
        comp=list(read(dest/'comparacoes.tsv'))
        robust={(r['grupo'],r['contraste']):r for r in read(dest/'robustez.tsv')}
        assert len(glob)*3==len(comp)==len(robust)
        assert all(abs(float(r['log2FC'])-float(robust[r['grupo'],r['contraste']]['log2FC']))<1e-6 for r in comp)
        x=out[approach]={'testaveis':len(glob),'globais':sum(float(r['q_BH'])<.05 for r in glob),
                'r_entre_tecnicas':[round(i,4) for i in (min(cors),statistics.median(cors),max(cors))]}
        by_id=defaultdict(dict)
        for r in comp:by_id[r['grupo']][r['contraste']]=r
        for c in [AB,AC,BC]:
            sig=[r for r in comp if r['contraste']==c and float(r['q_BH_conjunto'])<.05]
            stable=[r for r in sig if all(robust[r['grupo'],c][k]=='TRUE' for k in ('mesmo_sentido_tempo','mesmo_sentido_sem_uma'))]
            x[c]={'q_abaixo_005':len(sig),'aumentaram':sum(float(r['log2FC'])>0 for r in sig),
                        'diminuiram':sum(float(r['log2FC'])<0 for r in sig),'mesmo_sentido':len(stable)}
        # Aproximação descritiva. A ausência de significância em C vs B não define equivalência.
        pattern=[]
        for key,cc in by_id.items():
            ab,ac,bc=[float(cc[k]['log2FC']) for k in (AB,AC,BC)]
            assert abs(ab+ac-bc)<1e-5
            qr=[float(cc[k]['q_BH_conjunto']) for k in (AB,AC,BC)]
            close=abs(bc)<abs(ab) and ab*ac<0
            supported=close and max(qr[:2])<.05
            stable=all(robust[key,c][k]=='TRUE' for k in ('mesmo_sentido_tempo','mesmo_sentido_sem_uma') for c in (AB,AC))
            pattern.append([key,cc[AB]['descricao'],ab,ac,bc,*qr,close,supported,stable])
        pattern.sort(key=lambda r:(not r[-2],not r[-1],max(r[5:7])))
        table(dest/'aproximacao_controle.tsv',['grupo','descricao','log2_A_menos_B','log2_C_menos_A','log2_C_menos_B','q_AB','q_CA','q_CB','mais_perto_de_B','aproximacao_com_dois_q','sinais_estaveis_AB_CA'],pattern)
        x['aproximacao_com_dois_q']=sum(r[-2] for r in pattern)
        x['aproximacao_com_dois_q_e_sinais_estaveis']=sum(r[-2] and r[-1] for r in pattern)
        x['familias_comparaveis']=[r['familia'] for r in read(dest/'perfil_nitrogenio.tsv') if r['teste']=='TRUE']
        for suffix in ('','_nitrogenio'):
            path=dest/('distancias'+suffix+'.tsv')
            if path.exists():
                dr=list(read(path))
                x['proximidade'+suffix]=[dr[0]['perfis_completos'],dr[0]['mais_proxima_de'],dict(Counter(r['mais_proxima_de'] for r in dr[1:]))]
    (root/'resumo.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print('Resumo validado em',root/'resumo.json')
if __name__=='__main__':
    for name in sys.argv[1:]:summary(name)
