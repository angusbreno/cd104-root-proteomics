"""Vincula o acesso de referência à sua anotação. Separa GO declarado, categorias amplas, ortologia e vias."""
import csv,gzip,json,re,hashlib
from pathlib import Path
from functools import lru_cache
from collections import defaultdict,Counter
F=Path('bancos/funcional');D=Path('resultados/funcional');P=Path('resultados/apresentacao')
D.mkdir(exist_ok=True)
def ler(p):return csv.DictReader(p.open(),delimiter='\t')
def txt(fn):return (F/(fn+'.txt')).read_text()
def pares(fn):
    for s in txt(fn).splitlines():
        if s:yield s.split('\t',1)
def gravar(fn,h,r):
    with (D/(fn+'.tsv')).open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(h);w.writerows(r)
def js(f,x): (D/(f+'.json')).write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False))
def join(x):return '; '.join(x)
def readjson(p):return json.loads(p.read_text())
def many(xs):return sorted(set(xs))
def get(db,keys):return many(y for x in keys for y in db.get(x,()))
def parse_go():
    for b in (F/'go-basic.obo').read_text().split('[Term]\n')[1:]:
        b=b.split('\n\n',1)[0]
        k=re.search('id: (GO:[0-9]+)',b)[1]
        if 'is_obsolete: true' in b:
            repl=re.findall('replaced_by: (GO:[0-9]+)',b)
            if len(repl)==1:alias[k]=repl[0]
            continue
        terms[k]=re.search(r'\nname: (.+)',b)[1]
        ns[k]=re.search(r'\nnamespace: (.+)',b)[1]
        for x in re.findall('alt_id: (GO:[0-9]+)',b):alias[x]=k
        parents[k]=set(re.findall(r'\n(?:is_a: |relationship: part_of )(GO:[0-9]+)',b))
        for x in re.findall('subset: goslim_(plant|prokaryote)\n',b):sub[x].add(k)
    for x in sub.values():x.difference_update(['GO:0003674','GO:0008150','GO:0005575'])
@lru_cache(None)
def ascend(k):
    if k not in ns:return frozenset()
    return frozenset([k]).union(*(ascend(t) for t in parents[k] if ns.get(t)==ns[k]))
def slim(xs,kind):
    # Para cada anotação específica, manter todos os ancestrais mínimos no subconjunto.
    sel=set()
    for k in xs:
        a=ascend(alias.get(k,k))&sub[kind]
        sel.update(k for k in a if not any(k!=y and k in ascend(y) for y in a))
    return sorted(sel)
def fields(s):return [v.strip() for v in s.split(';') if v.strip()]
ns={};terms={};alias={};parents={};sub=defaultdict(set)
parse_go()
m={r['Acesso']:r for db in ['sage','ampliado'] for r in ler(P/(db+'_membros.tsv'))}
d=readjson(P/'ampliado_final.json'); g=readjson(P/'ampliado_grupos.json');review=readjson(P/'sage_final.json')
ref={r[0] for r in d['proteinas']}; members={k for row in g['grupos'] for k in row[13].split(', ')}
src={}
for source in ['trigo','tribo','SmR1']:
    with gzip.open(F/(source+'.tsv.gz'),'rt') as f:
        for r in csv.reader(f,delimiter='\t'):
            if r[0] in m:
                assert r[0] not in src or src[r[0]]==r
                src[r[0]]=r
assert set(src)==set(m),set(m)-set(src)
codes={'4565':'taes','4513':'hvg','757424':'hse'}
kog=defaultdict(set);paths=defaultdict(set);up=defaultdict(set);gid=defaultdict(set)
for org in ('taes','hse','hvg'):
    assert {'taes':'Triticum aestivum','hse':'Herbaspirillum seropedicae SmR1','hvg':'Hordeum vulgare'}[org] in txt('info_'+org)
    for gene,k in pares('link_ko_'+org):kog[gene].add(k.split(':')[1])
    for gene,k in pares('link_pathway_'+org):paths[gene].add(k.split(':')[1])
    for gene,acc in pares('conv_uniprot_'+org):
        if acc[3:] in m:up[(org,acc[3:])].add(gene)
    if org!='hse':
        for gene,ext in pares('conv_ncbi-geneid_'+org):gid[(org,ext.split(':')[1])].add(gene)
ko=dict(pares('list_ko'));maps=dict(pares('list_pathway'))
brit={}
for a in json.loads(txt('get_br_br08901_json'))['children']:
    for b in a['children']:
        for row in b.get('children',[]):
            key='map'+row['name'][:5]
            brit[key]=b['name']
ids=defaultdict(set);other=Counter();header=['MF','BP','CC','Slim MF','Slim BP','Slim CC','KO','Via']
def clean(r,a):
    assert int(r[13])==int(m[a]['Resíduos']),a
    kind='prokaryote' if r[1]=='757424' else 'plant'
    go=[]
    for i,value in enumerate(r[6:9]):
        row=[]
        for name,k in re.findall(r'(.*?) \[(GO:\d{7})\](?:; |$)',value):
            if k in alias:
                replacements.add((a,k,alias[k])); k=alias[k]
            terms.setdefault(k,name)
            if k not in ns and k not in alias:other[k]+=1
            if k in ns:assert ns[k]==['molecular_function','biological_process','cellular_component'][i]
            row.append(k)
        assert len(row)==value.count('[GO:'),value
        go.append(many(row))
    slimgo=[slim(z,kind) for z in go]
    org=codes.get(r[1]);direct=fields(r[4])
    # As duas primeiras ligações são por acesso. O GeneID só completa acessos sem ligação direta.
    gs=many(x for x in direct if org and x.startswith(org+':'))
    method='UniProt' if gs else ''
    if not gs and up[(org,a)]:gs=sorted(up[(org,a)]);method='KEGG'
    if not gs and org:
        gs=get(gid,[(org,x) for x in fields(r[3])])
        if gs:method='GeneID'
    if not gs and org in ('taes','hvg'):
        locs=re.findall(r'\bLOC(\d+)\b',r[2])
        if len(locs)==1 and len(gid[(org,locs[0])])==1:gs=sorted(gid[(org,locs[0])]);method='LOC + GeneID'
    assert all(k.startswith(org+':') for k in gs)
    orth=get(kog,gs); pm=get(paths,gs);pa=many('map'+x[-5:] for x in pm)
    for k in orth:assert k in ko,k
    for x in pa:assert x in maps,x
    for k in sum(go+slimgo,[]):ids['go'].add(k)
    ids['ko'].update(orth);ids['map'].update(pa)
    return go+slimgo+[orth,pa,gs,method,r[1],r[5],r[12],r[11]]
replacements=set()
rec={a:clean(src[a],a) for a in sorted(m)}
gravar('go_substituidos',['Acesso','GO original','GO atual'],sorted(replacements))
pt=readjson(Path('scripts/funcional/pt.json')) if Path('scripts/funcional/pt.json').exists() else {}
def cat(k):
    if k.startswith('GO:'):return terms[k]
    if k.startswith('map'):return maps[k]
    return ko[k]
def label(k):return pt.get(k,cat(k))
dic={k:cat(k) for group in ids.values() for k in sorted(group)}
organ={a[10]:a[12] for a in rec.values()}
legend=sorted({k for a in rec.values()for xs in a[3:6] for k in xs}|ids['map'])
(D/'categorias.txt').write_text('\n'.join(k+' '+dic[k] for k in legend)+'\n')
print('acessos',len(rec),'GO sem pai nesta versão',other,'categorias',len(legend))
def common(members):
    return [sorted(set.intersection(*(set(rec[a][i]) for a in members))) for i in range(8)]
def groupRows(g):
    for tipo,rs,col in [('Grupo',g['grupos'],13),('Classe',g['classes'],6)]:
        for r in rs:
            members=r[col].split(', ');cs=common(members)
            yield [tipo,r[0],r[1],len(members),*[join(l) for l in cs]]
full=[*header,'Genes KEGG','Vínculo','TaxID','EC','Organismo de referência','Revisão']
gravar('acessos',['Acesso','Nome',*full],([a,m[a]['Nome completo'],*[join(z) if type(z)==list else z for z in r]] for a,r in rec.items()))
gravar('dicionario',['ID','Termo original','Nome para exibição','Sistema KEGG'],([k,dic[k],label(k),brit.get(k,'')] for k in sorted(dic)))
gravar('consensos',['Tipo','ID','Origem','Membros',*header],groupRows(g))
gravar('consensos_revisado',['Tipo','ID','Origem','Membros',*header],groupRows(readjson(P/'sage_grupos.json')))
gravar('vinculos_kegg',['Acesso','Vínculo','Gene','KO','Vias do organismo'],([a,x[9],v,join(sorted(kog[v])),join(sorted(paths[v]))] for a,x in rec.items() for v in x[8]))
for org in ('Planta','SmR1'):
    acc=[r[0] for r in d['proteinas'] if r[2]==org]
    print(org,len(acc),[sum(bool(rec[a][i]) for a in acc) for i in range(9)],'GO',sum(any(rec[a][:3]) for a in acc),'KEGG',Counter(rec[a][9] for a in acc))
    print('00910',[(a,m[a]['Nome completo'])for a in acc if 'map00910' in rec[a][7]])
    for i in (3,4,5,7):
        print(i,[(label(k),count) for k,count in Counter(k for a in acc for k in rec[a][i]).most_common(5)])
print('Sem local',len([a for a in ref if not rec[a][2] and src[a][9]]))
def renderList(keys):return join(label(k)+' ['+k+']' for k in keys) or None
simple=[];grouped=[];assoc=[]
for r in d['proteinas']:
    a=r[0];parts=rec[a]
    simple.append([a,r[1],r[2],parts[12],*[renderList(keys) for keys in parts[3:6]],join(parts[8]) or None,join(parts[6]) or None,renderList(parts[7]),parts[9] or None,*[join(keys) or None for keys in parts[:3]]])
    for i in (0,1,2,6,7):
        for k in parts[i]:
            assoc.append([a,r[2],['Função','Processo','Componente',None,None,None,'KEGG KO','KEGG via'][i],k,cat(k),*r[12:15],r[10],*r[4:7]])
for org in ['Planta','SmR1']:
    for i in [3,4,5,7]:
        sets=defaultdict(list)
        for r in d['proteinas']:
            if r[2]!=org:continue
            for k in rec[r[0]][i] or ['-']:sets[k].append(r)
        for k,v in sorted(sets.items(),key=lambda x:(x[0]=='-',-len(x[1]),x[0])):
            grouped.append([org,header[i],k,label(k) if k!='-' else 'Sem grupo neste nível',len(v),*[sum(r[j]>=2 for r in v)for j in (12,13,14)],sum(r[10]=='B+A+C' for r in v),brit.get(k)])
gc=[[r[0],r[1],r[2],r[3],*[join(cs) or None for cs in common(r[13].split(', '))]]for r in g['grupos'] if r[3]>1]
js('excel',[simple,grouped,assoc,gc])
js('portal',dict(r={a:rec[a][:12] for a in sorted(ref|members)},names=dic,pt=pt,systems={k:brit.get(k,'') for k in ids['map']},species=organ))
gravar('resumo',['Origem','Eixo','ID','Grupo','Acessos','B','A','C','Nos três','Sistema KEGG'],grouped)
gravar('associacoes',['Acesso','Origem','Eixo','ID','Descrição','nB','nA','nC','Venn','B','A','C'],assoc)
print('Planilha',list(map(len,[simple,grouped,assoc])))

