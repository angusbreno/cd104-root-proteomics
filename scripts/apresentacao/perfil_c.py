"""Recontagem exploratória dos conjuntos com C no mesmo extremo contra A e B.
Execute na raiz do projeto. Não reúne p-valores nem atribui FDR à interseção.
"""
import csv,io,sys,math
from pathlib import Path
from statistics import mean

SOURCE=Path('resultados/ampliado/analise')
DEST=Path('resultados/funcional/perfil_c.tsv')
SAMPLES='B1 B3 B4 A1 A3 A4 C1 C2 C4'.split()
METHODS=['local','direta','alinhada']
CONTRASTS=['SNI_C_vs_SN_A','SNI_C_vs_CN_B']

def read(file):
    with file.open(encoding='utf8') as handle:
        yield from csv.DictReader(handle,delimiter='\t')

def profile():
    labels={}
    for r in read(Path('resultados/apresentacao/ampliado_membros.tsv')):
        labels.setdefault(r['ID'],set()).add(r['Acesso'])
    lookup={frozenset(v):k for k,v in labels.items()}
    effects={}
    quantities={}
    for method in METHODS:
        folder=SOURCE/method
        checks={(r['grupo'],r['contraste']):r for r in read(folder/'robustez.tsv')}
        quantities[method]={r['grupo']:r for r in read(folder/'abundancia_relativa_log2.tsv') if r['teste']=='TRUE'}
        for contrast in CONTRASTS:
            current={}
            for r in read(folder/'comparacoes.tsv'):
                if r['contraste']!=contrast:continue
                gid=r['grupo']
                ck=checks[gid,contrast]
                stable=all(ck[k]=='TRUE' for k in ['mesmo_sentido_tempo','mesmo_sentido_sem_uma'])
                assert gid not in current
                current[gid]=(float(r['log2FC']),float(r['q_BH_conjunto']),stable)
            effects[method,contrast]=current
    common=set.intersection(*(set(x) for x in effects.values()))
    selected=[]
    fermentation=[]
    for gid in sorted(common):
        tests=[mat[gid] for mat in effects.values()]
        tid=lookup[frozenset(gid.split(';'))]
        if tid in ('T2790','T2882','T2883'):
            fermentation.append(dict(id=tid,accessions=gid,records=[
                [method,*[x for contrast in CONTRASTS
                          for fc,q,stable in [effects[method,contrast][gid]] for x in (2**fc,q)]]
                for method in METHODS]))
        if not all(q<.05 and ok for fc,q,ok in tests):continue
        if not (all(fc>0 for fc,q,ok in tests) or all(fc<0 for fc,q,ok in tests)):continue
        sign=1 if tests[0][0]>0 else -1
        records=[]
        for method in METHODS:
            row=quantities[method][gid]
            v=[None if row[s]=='NA' else float(row[s]) for s in SAMPLES]
            above=False
            if None not in v:
                above=min(sign*x for x in v[6:])>max(sign*x for x in v[:6])
            vals=[]
            for i,contrast in enumerate(CONTRASTS):
                fc,q,stable=effects[method,contrast][gid]
                ref=v[3:6] if i==0 else v[:3]
                delta=mean(x for x in v[6:] if x is not None)-mean(x for x in ref if x is not None)
                assert abs(delta-fc)<1e-7,(method,tid,contrast)
                vals.extend([2**fc,q])
            records.append([method,*vals,int(row['sequencias_quantificadas']),above,*v])
        selected.append(dict(id=tid,accessions=gid,name=row['descricao'],direction=sign,
                             separated=all(r[6] for r in records),records=records))
    assert len(fermentation)==3
    return dict(total=len(common),samples=SAMPLES,rows=selected,fermentation=fermentation)

if __name__=='__main__':
    d=profile()
    with io.StringIO() as out:
        writer=csv.writer(out,delimiter='\t',lineterminator='\n')
        writer.writerow(['ID','Acessos','Descrição','Direção C','Método','C/A','q C/A','C/B','q C/B','Sequências quantificadas','Sem sobreposição nas 9 amostras',*['log2 '+s for s in SAMPLES]])
        for row in d['rows']:
            for r in row['records']:writer.writerow([row['id'],row['accessions'],row['name'],row['direction'],*r])
        body=out.getvalue()
    if '--conferir' in sys.argv:
        expected=list(csv.reader(DEST.read_text(encoding='utf8').splitlines(),delimiter='\t'))
        actual=list(csv.reader(body.splitlines(),delimiter='\t'))
        assert actual[0]==expected[0] and len(actual)==len(expected)
        for a,b in zip(actual[1:],expected[1:]):
            assert a[:5]==b[:5] and a[9:]==b[9:]
            assert all(math.isclose(float(a[k]),float(b[k]),rel_tol=1e-10) for k in range(5,9))
        assert (d['total'],len(d['rows']),sum(r['direction']>0 for r in d['rows']),sum(r['separated'] for r in d['rows']))==(899,11,5,9)
        for item in d['fermentation']:
            assert all(ca>1 and cb>1 and qb<.05 for _,ca,qa,cb,qb in item['records'])
            assert max(r[2] for r in item['records'])>=.05
    else:
        DEST.write_text(body,encoding='utf8')
    print('Comuns',d['total'],'Selecionados',len(d['rows']),'Acima',sum(r['direction']>0 for r in d['rows']))
    for r in d['rows']:print(r['id'],r['direction'],r['separated'],[v[5] for v in r['records']],r['name'][:40])

