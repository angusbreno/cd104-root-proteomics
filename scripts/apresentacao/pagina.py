"""Página autônoma de consulta, com os dados e os materiais embutidos."""
from pathlib import Path
from publicar_dados import D,O,lire
from collections import defaultdict
from buscar import fasta
from evidencias import il
from perfil_c import profile
import json,base64
P=Path(__file__).parent
d=json.loads((D/'ampliado_final.json').read_text())
f=json.loads((D/'ampliado_grupos.json').read_text())
g=json.loads((D/'ampliado.json').read_text())
d.update(f)
fun=Path('resultados/funcional')
d['fn']=json.loads((fun/'portal.json').read_text())
import csv
def linhas(name):
    with (fun/(name+'.tsv')).open() as f:return list(csv.reader(f,delimiter='\t'))[1:]
d['tests']=linhas('enriquecimento')
d['patterns']=linhas('padroes')
d['perfilC']=profile()
d['bact']=linhas('bacteria_duas_buscas')
d['checks']=json.loads(Path('resultados/validacao/esperado.json').read_text())
d['hits']=list(lire('../validacao/intersecao_nif.tsv'))
d['pca3']=[[r['amostra'],*[float(r['PC'+str(k)]) for k in [1,2,3]]]for r in lire('ampliado_unico_pca3.tsv')]
d['var']=[float(v) for v in list(next(lire('ampliado_unico_pca3.tsv')).values())[4:]]
d['ref']=json.loads((D/'sage_final.json').read_text())['proteinas']
d['gpeps']=defaultdict(list)
for r in g['peptideos']:d['gpeps'][r[0]].append([r[2],*r[9:12]])
d['gnames']={r['Acesso']:[r['Nome completo'],r['Gene']] for r in lire('ampliado_membros.tsv')}
d['gdet']={r[0]:r[-9:] for r in g['deteccoes']}
d['pos']=defaultdict(list)
focus={r[0] for r in d['proteinas']}
ids=defaultdict(set)
for r in lire('ampliado_membros.tsv'):
    if r['Acesso'] in focus:ids[r['Acesso']].add(r['ID'])
for a,groups in ids.items():
    seqs={il(p[0]) for k in groups for p in d['gpeps'][k]}
    unique={il(p[0]) for p in d['pep'][a]}
    d['pos'][a]=[seqs,unique,[]]
for r in lire('posicoes.tsv'):
    a=r['acesso']
    if a in focus and r['IL'] in d['pos'][a][0]:d['pos'][a][2].append([int(r['inicio']),int(r['fim']),int(r['IL'] in d['pos'][a][1])])
d['pos']={a:r[2] for a,r in d['pos'].items()}
for r in d['proteinas']:
    aa=set();uu=set()
    for x,y,u in d['pos'][r[0]]:
        aa.update(range(x,y+1))
        if u:uu.update(range(x,y+1))
    assert abs(len(aa)/r[19]-r[7])<1e-8 and abs(len(uu)/r[19]-r[18])<1e-8
d['raw']={r['biologica']:[]for r in lire('../ampliado/analise/qc.tsv')}
for r in lire('../ampliado/analise/qc.tsv'):d['raw'][r['biologica']].append([r['corrida'],int(r['ms2']),int(r['total']),r['data_instrumento']])
d['anexos']={n:base64.b64encode((O/n).read_bytes()).decode() for n in ['Proteomica_CD104.xlsx','Figuras_CD104.pdf','Mapa_completo.pdf','Venn_com_identidades.pdf']}
def enc(x):
    if type(x)==float:return round(x,9)
    if isinstance(x,dict):return {k:enc(v) for k,v in x.items()}
    if isinstance(x,list):return list(map(enc,x))
    return x
s=(P/'portal.html').read_text().replace('/*__CODE__*/',(P/'portal.js').read_text()).replace('/*__CSS__*/',(P/'portal.css').read_text()).replace('/*__DATA__*/',json.dumps(enc(d),separators=(',',':'),ensure_ascii=False).replace('</','<\\/'))
s=s.replace('/* adicionais */',(P/'funcional.js').read_text()+'\n'+(P/'cenas.js').read_text()).replace('</style>',(P/'funcional.css').read_text()+'</style>')
dest=O.parent/'index.html'
dest.write_text(s)
print(dest,round(dest.stat().st_size/1024**2,1),'MB')
