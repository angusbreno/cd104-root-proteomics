import csv,json,shutil,zipfile,io
from collections import defaultdict,Counter
from pathlib import Path
D=Path('resultados/apresentacao')
O=Path('docs/downloads')
regions=['B+A+C','B+A','B+C','A+C','B','A','C','Fora']
def lire(fn):
    with (D/fn).open() as f:yield from csv.DictReader(f,delimiter='\t')
def present(name):
    data=json.loads((D/(name+'_unico.json')).read_text())
    names={r['Acesso']:r['Nome completo'] for r in lire(name+'_membros.tsv')}
    m={r[0]:r for r in data['proteinas']}
    for a,r in m.items():r[1]=names[a]
    for k in ('mapa','relativas'):
        for r in data[k]:r[2]=names[r[0]]
    cas=defaultdict(list)
    for a,b,s,o,nB,nA,nC,psm,il in data['sequencias']:cas[a].append([s,nB,nA,nC])
    data['pep']=cas
    l=sorted([r for r in m.values() if r[2]=='Planta'],key=lambda r:(regions.index(r[10]),r[1].lower(),r[0]))
    data['identidades']=[[r[10],r[11],r[0],r[1],r[20],r[9],*r[12:15],r[7],*r[4:7]] for r in l]
    if name=='ampliado':
        data['contrastes']=[[r['Acesso'],m[r['Acesso']][1],r['par'].replace('_',' / '),*[float(r[k]) for k in ('log2FC','razao','inferior','superior','q','q_global')],*[int(r[k]) for k in ('nB','nA','nC')]]for r in lire(name+'_unico_contrastes.tsv')]
        data['pca']=[[r['amostra'],*[float(r[k]) for k in ['PC1','PC2','pct1','pct2']]] for r in lire(name+'_unico_pca.tsv')]
    data['ordem']=regions
    (D/(name+'_final.json')).write_text(json.dumps(data,ensure_ascii=False,allow_nan=False))
    return data
if __name__=='__main__':
    main=present('ampliado');small=present('sage')
    with zipfile.ZipFile(O/'Dados_CD104.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
        for path in sorted(Path('resultados/funcional').iterdir()):
            if path.suffix in ('.tsv','.md'):z.write(path,'funcional/'+path.name)
        for path in sorted(D.glob('*.tsv')):
            z.write(path,'tabelas/'+path.name)
        for name in ['ampliado','sage']:
            for f in ['qc.tsv','local/normalizacao.tsv']:
                z.write('resultados/'+name+'/analise/'+f,'tabelas/'+name+'_'+Path(f).name)
        for k in [1,2]:
            for reg in regions[:-1]:
                entries=[r for r in main['proteinas'] if r[2]=='Planta' and r[12-k]==reg]
                buf=io.StringIO();w=csv.writer(buf,delimiter=';',lineterminator='\n')
                w.writerow(['Acesso UniProt','Proteína','Gene','Região','Únicos','B n','A n','C n','Sequências únicas observadas no estudo'])
                for r in sorted(entries,key=lambda r:r[1].lower()):w.writerow([r[0],r[1],r[20],reg,r[9],*r[12:15],', '.join(s[0] for s in main['pep'][r[0]])])
                z.writestr(f'Venn_{k}_de_3/{reg}.csv',buf.getvalue().encode('utf-8-sig'))
        if (D/'LEIA-ME.md').exists():z.write(D/'LEIA-ME.md','LEIA-ME.md')
    print(len(main['identidades']),'identidades vegetais')

