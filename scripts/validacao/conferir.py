"""Verificação independente com a biblioteca padrão do Python. Execute da raiz da pasta descompactada."""
from pathlib import Path
import sys,csv,hashlib,math,json,re,statistics as st,os
from collections import Counter,defaultdict
from bisect import bisect_left
if not __debug__: raise SystemExit("Execute sem -O para preservar todos os testes.")
os.chdir(Path(__file__).resolve().parents[2])
D=Path('resultados');P=D/'apresentacao';V=D/'validacao';F=D/'funcional'
def ler(n):
    with open(n,encoding='utf-8',newline='') as f:yield from csv.DictReader(f,delimiter='\t')
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def comp(x,y):
    if x in ('',None) or y in ('',None):assert x in ('',None) and y in ('',None),(x,y)
    else:assert math.isclose(float(x),float(y),rel_tol=1e-8,abs_tol=1e-10),(x,y)
def jsonread(n):return json.loads(Path(n).read_text(encoding='utf-8'))
R={}
def registrar(codigo,valor):
    print(codigo,valor,flush=True);R[codigo]=valor
if Path('SHA256SUMS').exists():
    rows=Path('SHA256SUMS').read_text(encoding='utf-8').splitlines()
    for l in rows:
        key,n=l.split('  ',1)
        assert Path(n).is_file() and sha(n)==key,'Conteúdo divergente em '+n
    print('Integridade do pacote conferida',len(rows),'arquivos',flush=True)
orig={r['corrida']:r for r in ler(V/'originais.tsv')}
raw=list(ler('inventario_RAW.tsv'))
assert len(raw)==len(orig)==18 and set(Counter(r['replica_biologica'] for r in raw).values())=={2}
assert Counter(r['condicao'] for r in raw)=={'CN_B':6,'SN_A':6,'SNI_C':6}
for r in raw:
    k=r['replica_biologica']+'_'+r['sufixo_tecnico_original']
    assert orig[k]['SHA_RAW']==r['sha256'] and orig[k]['RAW']==r['arquivo']
    if '--originais' in sys.argv:
        for z in ('RAW','mzML'):assert sha(orig[k][z])==orig[k]['SHA_'+z],orig[k][z]
registrar('01_injecoes_e_amostras',[len(raw),len(set(x['replica_biologica'] for x in raw))])
def il(p):return p.replace('I','L')
def rowsasp(n):return ler(P/('ampliado_unico_'+n+'.tsv'))
members=defaultdict(set);seqs=defaultdict(dict)
pos=defaultdict(lambda:defaultdict(list))
for r in ler(P/'posicoes.tsv'):pos[r['IL']][r['acesso']].append((int(r['inicio']),int(r['fim'])))
# Refaz a exclusividade contra o FASTA inteiro por índice independente de prefixos de sete resíduos.
patterns=defaultdict(list)
for p in pos:patterns[p[:7]].append(p)
remaining=set((p,a,u,v) for p in pos for a in pos[p] for u,v in pos[p][a])
def checkseq(a,x):
    s=il(x)
    for k in range(len(s)-6):
        for p in patterns.get(s[k:k+7],()):
            if s.startswith(p,k):remaining.remove((p,a,k+1,k+len(p)))
    if a in needs:seqs[a]=s
needs={r['Acesso'] for r in rowsasp('proteinas')}
if '--rapido' not in sys.argv:
    a='';buf=[]
    for l in open('bancos/contraprova/busca_ampliada.fasta'):
        if l.startswith('>'):
            if a:checkseq(a,''.join(buf))
            head=l[1:].split()[0];a=head.split('|')[1] if '|' in head else head;buf=[]
        else:buf.append(l.strip())
    checkseq(a,''.join(buf));assert not remaining
    print('Todas as ocorrências I/L conferidas no FASTA.',flush=True)
del remaining
NIF={'nifH':'D8IZK5','nifD':'D8IZK4','nifK':'D8IZK3'}
ps=defaultdict(lambda:defaultdict(set));pg=defaultdict(set);nd={};NI={};counts=[];pools={}
bac={r['Acesso']:r for r in ler(F/'bacteria_duas_buscas.tsv')}
for name in ['sage','ampliado']:
    base=D/name;A=base/'analise'
    info={r['arquivo']:r['corrida'] for r in ler(A/'qc.tsv')}
    assert set(info.values())==set(orig)
    accept={};nd[name]=set()
    for r in ler(base/'results.sage.tsv'):
        if r['rank']!='1' or r['label']!='1':continue
        qq=tuple(float(r[t])for t in ['spectrum_q','peptide_q','protein_q'])
        if not all(0<=v<=.01 for v in qq):continue
        key=(info[r['filename']],r['scannr'].split('scan=')[-1])
        assert key not in accept
        g=';'.join(sorted(k.split('|')[1] if '|' in k else k for k in r['proteins'].split(';')))
        accept[key]=(r['peptide'],g,qq,r['charge'])
    counts.append(len(accept));NI[name]={}
    for r in ler(A/'psm_filtrados.tsv'):
        key=(r['corrida'],r['scan']);pep,group,q,z=accept.pop(key)
        assert (pep,group,z)==(r['peptidoforma'],r['grupo'],r['carga'])
        assert q==tuple(float(r[t])for t in ['q_psm','q_peptideo','q_conjunto'])
        assert re.sub('[^A-Z]','',pep)==r['sequencia'] and key[0].split('_')[0]==r['biologica']
        p=il(r['sequencia'])
        if group in bac and r['atribuicao']=='candidato_SmR1' and set(pos[p])=={group}:nd[name].add((group,*key,p))
        if group in NIF.values():NI[name][key]=(p,group,pep+'/'+z)
        if name=='ampliado' and r['atribuicao'] in ('planta','candidato_SmR1'):
            pg[group].add(p)
            for a in group.split(';'):
                assert a in pos[p]
                ps[a][r['biologica']].add(p)
    assert not accept
registrar('02_PSM_tres_filtros_revisado_ampliado',counts)
u={a:{p for pp in v.values() for p in pp if len(pos[p])==1} for a,v in ps.items()}
assert {a for a,v in u.items() if v}==needs
assert {(a,p)for a in needs for p in u[a]}=={(r['Acesso'],r['Sequência IL'])for r in rowsasp('sequencias')}
T='BAC';proteins={r['Acesso']:r for r in rowsasp('proteinas')};vn=[Counter(),Counter()]
for a,r in proteins.items():
    nr=[]
    for c in T:
        n=sum(bool(u[a]&p) for b,p in ps[a].items() if b.startswith(c))
        assert n==int(r[c+' n ID']);nr.append(n)
    for cutoff in [1,2]:
        region='+'.join(k for k,n in zip(T,nr) if n>=cutoff) or 'Fora'
        assert r['Venn '+str(cutoff)+' de 3']==region
        if r['Origem']=='Planta':vn[cutoff-1][region]+=1
    allp=set.union(*ps[a].values())
    assert int(r['Peptídeos'])==len(allp) and int(r['Únicos'])==len(u[a])
    if seqs:assert len(seqs[a])==int(r['Resíduos'])
    for field,subset in [('Cobertura',allp),('Cob. únicos',u[a])]:
        covered={i for p in subset for i0,j in pos[p][a] for i in range(i0,j+1)}
        comp(r[field],len(covered)/int(r['Resíduos']))
registrar('03_proteinas_por_origem',dict(Counter(r['Origem'] for r in proteins.values())))
registrar('04_Venn_1_de_3_e_2_de_3',list(map(dict,vn)))
groups={r['Grupo']:r for r in ler(P/'ampliado_sem_exclusivos.tsv')}
assert {k for k,v in pg.items() if all(len(pos[p])>1 for p in v)}=={r['Membros'].replace(', ',';')for r in groups.values()}
for g in groups.values():
    aa=g['Membros'].split(', ')
    assert len(set(aa)&needs)==int(g['Acessos com único em outro grupo'])
    assert len(pg[';'.join(aa)])==int(g['Peptídeos'])
registrar('05_grupos_vegetais_sem_exclusivo_externo',sum(r['Origem']=='Planta' and int(r['Acessos'])>1 and r['Acessos com único em outro grupo']=='0' for r in groups.values()))
evid=defaultdict(set)
for p in set.union(*pg.values()):
    for a in pos[p]:
        if a in ps:evid[a].add(p)
eq=defaultdict(set)
for a,s in evid.items():eq[tuple(sorted(s))].add(a)
assert {tuple(sorted(v))for v in eq.values() if len(v)>1}=={tuple(r['Membros'].split(', '))for r in ler(P/'ampliado_indistinguiveis.tsv')}
registrar('06_classes',sum(len(v)>1 for v in eq.values()))
# Reconstrução desde as áreas locais e fatores preservados.
sh={r['corrida']:float(r['ajuste_log2'])for r in ler(A/'local/normalizacao.tsv')}
S=sorted(sh);B=sorted({s.split('_')[0] for s in S})
signals=defaultdict(list)
def put(a,p,pep,run,val):
    if a in needs and p in u[a] and val not in ('NA',''):
        signals[a,p,pep,run.split('_')[0]].append(math.log2(float(val))-sh[run])
for r in ler(A/'lfq_local.tsv'):
    for run in S:put(r['grupo'],r['sequencia_IL'],r['peptidoforma'],run,r[run])
for r in ler(P/'xic_bacterias.tsv'):
    if r['busca']=='ampliado':put(r['grupo'],r['IL'],r['forma'],r['corrida'],r['area'])
med=st.median;forms=defaultdict(dict);pool=defaultdict(lambda:defaultdict(list))
for (a,p,pep,b),values in signals.items():forms[a,p,pep][b]=st.mean(values)
for (a,p,pep),xx in forms.items():
    for b,v in xx.items():
        pool[a,b,0][p].append(v)
        if len(xx)>=3:pool[a,b,1][p].append(v-med(xx.values()))
by={};tested=set()
for j,tab in enumerate(['intensidades','relativas']):
    for row in rowsasp(tab):
        a=row['Acesso'];v={}
        for b in B:
            z=pool[a,b,j]
            if z:
                y=med([med(vs) for vs in z.values()])
                v[b]=y if j else 2**y
            comp(row[b],v.get(b))
        if not j:
            for c in T:
                xx=[math.log2(y) for b,y in v.items() if b[0]==c]
                comp(proteins[a][c+' normalizada'],2**st.mean(xx) if xx else None)
        elif proteins[a]['Origem']=='Planta':
            by[a]=v
            if all(sum(b[0]==k for b in v)>=2 for k in T):tested.add(a)
registrar('07_comparaveis_e_completas',[len(tested),sum(len(v)==9 for v in by.values())])
def bh(rows):
    q=1.
    for i,r in reversed(list(enumerate(sorted(rows,key=lambda a:float(a['p'])),1))):
        q=min(q,len(rows)*float(r['p'])/i);comp(q,r['q'])
pairs=list(rowsasp('contrastes'));globalf=list(rowsasp('global'));bh(globalf);bh(pairs)
assert {r['Acesso'] for r in globalf}==tested and len(pairs)==len(tested)*3
assert {(r['Acesso'],r['par'])for r in pairs}=={(a,k)for a in tested for k in ('A_B','C_A','C_B')}
for r in pairs:
    xx=by[r['Acesso']];i,k=r['par'].split('_')
    mean=lambda t:st.mean(v for b,v in xx.items() if b[0]==t)
    comp(r['log2FC'],mean(i)-mean(k));comp(r['razao'],2**(mean(i)-mean(k)))
registrar('08_contrastes_q_menor_005',dict(Counter(r['par']for r in pairs if float(r['q'])<.05)))
nif=jsonread(V/'picos_nif.json'); reference=jsonread(D/'nitrogenase_concordancia.json')
mass=dict(zip('ARNDCEQGHILKMFPSTWYV',[71.037114,156.101111,114.042927,115.026943,103.009185,129.042593,128.058578,57.021464,137.058912,113.084064,113.084064,128.094963,131.040485,147.068414,97.052764,87.032028,101.047679,186.079313,163.063329,99.068414]))
for name in NI:
    vi=set()
    for r in ler(D/name/'analise/nitrogenase_espectros.tsv'):
        run,scan,g,p=r['corrida'],r['scan'],r['gene'],r['sequencia_IL']
        assert NI[name][run,scan]==(p,NIF[g],r['forma_carga'])
        rt,mz,it=nif[run+'#'+scan];assert abs(rt-60*float(r['rt_min']))<.1
        form,z=r['forma_carga'].split('/')
        aa=[mass[x]+float(mm or 0)for x,mm in re.findall(r'([A-Z])(?:\[([+\-0-9.]+)\])?',form)]
        if form.startswith('['):aa[0]+=float(form[1:form.index(']')])
        comp(float(r['mz_teorico']),round(1.00727646662+(sum(aa)+18.010565)/int(z),6))
        def match(neutral):
            for charge in range(1,min(3,int(z))):
                m=1.00727646662+neutral/charge
                j=bisect_left(mz,m-.5)
                while j<len(mz) and mz[j]<=m+.5:
                    if it[j]>0:return True
                    j+=1
            return False
        bs={j for j in range(1,len(aa)) if match(sum(aa[:j]))}
        ys={j for j in range(1,len(aa)) if match(sum(aa[j:])+18.010565)}
        assert (len(bs),len(ys),len(bs|ys))==tuple(int(r[k])for k in ['b_compativeis','y_compativeis','ligacoes_cobertas'])
        if bs and ys and len(bs|ys)>=.6*(len(aa)-1) and r['area']!='NA' and float(r['cosseno_M_M1'])>=.7 and int(r['pontos'])>=3 and set(pos[p])=={NIF[g]}:
            vi.add((g,run,scan,p))
    pools[name]=vi
hits=pools['sage']&pools['ampliado']
for g in NIF:
    part=[s for s in sorted(hits) if s[0]==g];n=len({s[3]for s in part})
    assert len(part)==reference[g]['concordantes_com_isotopo_e_fragmentacao'] and n==reference[g]['sequencias_concordantes']
    registrar('09_'+g,[len(part),n,sorted({s[1].split('_')[0]for s in part})])
def vals(x):return set(x.split('; ')) if x else set()
func={r['Acesso']:r for r in ler(F/'acessos.tsv')}
if (V/'intersecao_nif.tsv').exists():
    assert sorted(hits)==[(r['gene'],r['corrida'],r['scan'],r['sequencia_IL'])for r in ler(V/'intersecao_nif.tsv')]
if '--gerar' in sys.argv:
    with (V/'intersecao_nif.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['gene','corrida','scan','sequencia_IL']);w.writerows(sorted(hits))
for org in ['Planta','SmR1']:
    acc=[a for a,r in proteins.items() if r['Origem']==org]
    registrar('10_GO_KO_via_'+org,[sum(any(func[a][k] for k in ks)for a in acc)for ks in [('MF','BP','CC'),('KO',),('Via',)]])
cl={r['Classe']:r for r in ler(P/'ampliado_indistinguiveis.tsv')}
ng=[]
for row in ler(F/'consensos.tsv'):
    x=(groups if row['Tipo']=='Grupo' else cl)[row['ID']]
    aa=x['Membros'].split(', ')
    for k in ('MF','BP','CC','Slim MF','Slim BP','Slim CC','KO','Via'):
        assert set.intersection(*(vals(func[a][k])for a in aa))==vals(row[k])
    if row['Tipo']=='Grupo' and row['Origem']=='Planta' and 'map00910' in vals(row['Via']) and len(aa)>1:ng.append(row['ID'])
registrar('11_grupos_vegetais_map00910',sorted(ng))
same=nd['sage']&nd['ampliado']
assert sorted(same)==[tuple(r.values()) for r in ler(F/'bacteria_espectros.tsv')]
for a,b in bac.items():
    sig=[r for r in same if r[0]==a]
    assert len(sig)==int(b['Espectros comuns']) and len({r[-1] for r in sig})==int(b['Únicos em comum'])
    assert sum(not r[1].startswith('C')for r in sig)==int(b['Espectros comuns em A ou B'])
    for sample in ('C1','C2','C4'):assert int(b[sample])==len({r[-1]for r in sig if r[1].startswith(sample+'_')})
registrar('12_alvos_bacterianos_verificados',len(bac))
ora=list(ler(F/'enriquecimento.tsv')); index={(x['par'],x['Acesso']):x for x in pairs}
num=len(tested)
for row in ora:
    group={a for a in tested if row['Código'] in vals(func[a][row['Eixo']])}
    changed={a for a in tested if float(index[row['Par'],a]['q'])<.05 and ((float(index[row['Par'],a]['log2FC'])>0)==(row['Direção']=='maior'))}
    assert len(group&changed)==int(row['Interseção']) and len(group)==int(row['Total na categoria']) and len(changed)==int(row['Alteradas na direção'])
    assert set(row['Todas na categoria'].split(', '))==group
    n,m,x=len(group),len(changed),len(group&changed)
    cp=math.comb
    comp(sum(cp(m,i)*cp(num-m,n-i)for i in range(x,min(m,n)+1))/cp(num,n),row['p'])
    row['q']=row['q BH geral']
bh(ora)
registrar('13_categorias_testes_e_q_menor_005',[len(ora),sum(float(r['q'])<.05 for r in ora)])
def direction(a):
    r=[index[k,a]for k in ('C_A','C_B')]
    if max(float(x['q'])for x in r)<.05:
        if all(float(x['log2FC'])>0 for x in r):return 'acima'
        if all(float(x['log2FC'])<0 for x in r):return 'abaixo'
    return 'demais'
registrar('14_C_em_relacao_a_A_e_B',dict(Counter(map(direction,sorted(tested)))))
if '--gerar' in sys.argv and Path('SHA256SUMS').exists():raise RuntimeError('Preserve o pacote de validação.')
if '--gerar' in sys.argv:(V/'esperado.json').write_text(json.dumps(R,indent=2,sort_keys=True)+'\n')
else:assert R==jsonread(V/'esperado.json'),'Os resultados diferem do registro de referência'
print('Conferência concluída. A concordância computacional não demonstra atividade enzimática ou transferência de N.',flush=True)

