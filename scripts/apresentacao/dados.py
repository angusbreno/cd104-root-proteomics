"""Gera as tabelas de evidência, área local normalizada e matrizes das figuras."""
import statistics as st, math, json, csv, re
from collections import Counter,defaultdict
from pathlib import Path
from evidencias import read,table,il
from buscar import fasta
D=Path('resultados/apresentacao')
B=['B1','B3','B4','A1','A3','A4','C1','C2','C4']
C='BAC'
U=['B','A','C']
targets=Path('bancos/contraprova/busca_ampliada.fasta')
pos=defaultdict(lambda:defaultdict(list))
for r in read(D/'posicoes.tsv'):pos[r['IL']][r['acesso']].append((int(r['inicio']),int(r['fim'])))
wanted={a for ps in pos.values() for a in ps}
meta={}
for h,seq in fasta(targets):
    tag=h.split()[0]
    acc=tag.split('|')[1] if '|' in tag else tag
    if acc not in wanted:continue
    tax='SmR1' if ' OX=757424 ' in h else 'Planta'
    gene=re.search(r' GN=(\S+)',h)
    desc=h.split(' OS=')[0].split(' ',1)[-1]
    meta[acc]=(len(seq),desc,tax,gene[1] if gene else '',int(' OX=4565 ' in h),int(tag.startswith('sp|')),int('(Fragment)' not in h))
def cov(acc,pep):
    cover=set()
    for p in pep:
        for i,j in pos[p][acc]:cover.update(range(i,j+1))
    return len(cover)
def geo(v):return 2**st.mean(math.log2(x) for x in v) if v else None
def uniq(p,a=None):return len(pos[p])==1 and (a is None or a in pos[p])
def agg(x):return [geo([i for i in x[k:k+3] if i is not None]) for k in (0,3,6)]
def compact(desc):
    return desc if len(desc)<=58 else desc[:56].rsplit(' ',1)[0]+'…'
def status(pep):
    return [sum(len(pep.get(b,set()))>=2 for b in B if b[0]==k) for k in C]
def venn(cnt):return '+'.join(k for k,n in zip(C,cnt) if n>=2) or 'Fora'
def process(n):
    root=Path('resultados')/n/'analise'
    prefix='T' if n=='ampliado' else 'R'
    data=defaultdict(lambda:defaultdict(set))
    psms=Counter();pepobs=defaultdict(Counter);groups=defaultdict(set);source={};specific=defaultdict(lambda:defaultdict(set))
    for r in read(root/'psm_filtrados.tsv'):
        gid=r['grupo'];p=il(r['sequencia']);b=r['biologica']
        groups[p].add(gid)
        if r['atribuicao'] not in ['planta','candidato_SmR1']:continue
        assert pos[p] and set(gid.split(';'))<=set(pos[p]),(gid,p)
        data[gid][b].add(p)
        source[gid]='Planta' if r['atribuicao']=='planta' else 'SmR1'
        psms[gid,p,b]+=1;pepobs[gid,p][r['sequencia']]+=1
        for a in gid.split(';'):specific[a][b].add(p)
    shifts={x['corrida']:float(x['ajuste_log2']) for x in read(root/'local/normalizacao.tsv')}
    vals=defaultdict(lambda:defaultdict(lambda:defaultdict(lambda:defaultdict(list))))
    def put(g,p,form,run,raw):
        if raw in ('','NA') or len(groups[p])>1:return
        y=math.log2(float(raw))-shifts[run]
        vals[g][run.split('_')[0]][p][form].append(y)
    for r in read(root/'lfq_local.tsv'):
        for run in shifts:put(r['grupo'],r['sequencia_IL'],r['peptidoforma'],run,r[run])
    for r in read(D/'xic_bacterias.tsv'):
        if r['busca']==n:put(r['grupo'],r['IL'],r['forma'],r['corrida'],r['area'])
    exact={r['grupo']:r for r in read(root/'local/abundancia_relativa_log2.tsv')}
    panel={r['grupo']:r['familia'] for r in read(root/'grupos_nitrogenio.tsv')}
    nif={'D8IZK5':'NifH','D8IZK4':'NifD','D8IZK3':'NifK'}
    ids={g:prefix+str(i).zfill(4) for i,g in enumerate(sorted(data),1)}
    access=defaultdict(set)
    allrows=[];acrows=[];peprows=[];treat=[];bio=[];matrix={};heat={};members=[]
    for g in sorted(data):
        gid=ids[g];acc=g.split(';');s=source[g]
        for i in acc:access[i].add(gid)
        rep=sorted(acc,key=lambda a:(-meta[a][4],-meta[a][6],-meta[a][5],-meta[a][0],a))[0]
        length,desc,organ,gene=meta[rep][:4];assert organ==s
        tag=nif.get(g,panel.get(g,''))
        psets=[data[g][b] for b in B]
        allp=set.union(*psets)
        cnt=status(data[g]);reg=venn(cnt)
        area=[];nums=[]
        for b in B:
            by_seq={p:st.median([st.mean(z) for z in byform.values()]) for p,byform in vals[g][b].items()}
            assert set(by_seq)<=data[g][b]
            area.append(2**st.median(by_seq.values()) if by_seq else None)
            nums.append(len(by_seq))
        tmeans=agg(area)
        identified=[sum(len(x)>0 for x in psets[k:k+3]) for k in (0,3,6)]
        grp=[gid,rep,compact(desc),s,tag or None,*tmeans,cov(rep,allp)/length,len(allp),sum(uniq(p,rep) for p in allp),reg,len(acc),length,gene or None]
        allrows.append(grp)
        bio.append([gid,rep,*area,*nums])
        ts=[]
        for j,k in enumerate(C):
            ps=set.union(*psets[3*j:3*j+3])
            ts.extend([identified[j],cnt[j],len(ps),sum(uniq(p,rep) for p in ps),cov(rep,ps)/length if ps else None])
        treat.append([gid,rep,reg,*ts,*[len(p) for p in psets]])
        for p in sorted(allp):
            pp=pepobs[g,p].most_common()[0][0]
            counts=[sum(psms[g,p,b] for b in B if b[0]==k) for k in C]
            peprows.append([gid,rep,pp,'Sim' if uniq(p,rep) else 'Não',len(pos[p]),s,*counts,*[sum(p in data[g][b] for b in B if b[0]==k) for k in C],len(p)])
        for a in acc:
            members.append([gid,a,meta[a][1],meta[a][3],a==rep,meta[a][0],cov(a,allp)/meta[a][0],len(allp),sum(uniq(p,a) for p in allp)])
        if g in exact and exact[g]['teste']=='TRUE':
            ab=[float(exact[g][b]) if exact[g][b]!='NA' else None for b in B]
            matrix[gid]=[gid,rep,compact(desc),tag or None,int(exact[g]['sequencias_quantificadas']),*ab]
            if None not in ab and st.stdev(ab)>0:heat[gid]=[(i-st.mean(ab))/st.stdev(ab) for i in ab]
    for a in sorted(specific):
        ln,desc,s,gene=meta[a][:4];ps=set.union(*specific[a].values())
        metrics=[]
        for k in C:
            v=set.union(*(specific[a][b] for b in B if b[0]==k))
            metrics.extend([cov(a,v)/ln if v else None,len(v),sum(uniq(p,a) for p in v)])
        acrows.append([a,compact(desc),s,gene or None,ln,cov(a,ps)/ln,len(ps),sum(uniq(p,a) for p in ps),*metrics,', '.join(sorted(access[a]))])
    rank={row[0]:i for i,row in enumerate(sorted(allrows,key=lambda r:(r[4] not in nif.values(),not bool(r[4]),r[11]=='Fora',r[3],-r[9],r[0])))}
    allrows.sort(key=lambda r:rank[r[0]])
    for rows in (bio,treat,peprows):rows.sort(key=lambda r:rank[r[0]])
    assert all(r[9]>=r[10] and 0<r[8]<=1 for r in allrows)
    assert len(ids)==len(allrows)==len(bio)
    summary={}
    for origin in ['Planta','SmR1']:
        subtotal=Counter(r[11] for r in allrows if r[3]==origin)
        summary[origin]={reg:subtotal[reg] for reg in ['B','A','C','B+A','B+C','A+C','B+A+C','Fora']}
    mlist=sorted(matrix.values(),key=lambda r:rank[r[0]])
    top=sorted(heat,key=lambda g:(-st.stdev(matrix[g][5:]),g))[:24]
    top.sort(key=lambda g:(max(range(3),key=lambda k:sum(heat[g][k*3:k*3+3])),sum(heat[g][3:6]),g))
    heatrows=[[*matrix[g][:5],*heat[g]] for g in top]
    tab={'grupos':allrows,'replicas':bio,'deteccoes':treat,'peptideos':peprows,'acessos':acrows,'matriz':mlist,'mapa':heatrows,'venn':summary}
    short=['ID','Acesso','Proteína','Origem','Família','B normalizada','A normalizada','C normalizada','Cobertura','Peptídeos','Únicos','Venn','Acessos','Resíduos','Gene']
    files={'grupos':short,'replicas':['ID','Acesso',*B,*['n '+k for k in B]],'deteccoes':['ID','Acesso','Venn',*[f'{c} {l}' for c in C for l in ['n com 1+','n com 2+','Peptídeos','Únicos','Cobertura']],*B],
           'peptideos':['ID','Acesso','Sequência','Único','Correspondências','Origem','PSM B','PSM A','PSM C','n B','n A','n C','Resíduos'],
           'acessos':['Acesso','Proteína','Origem','Gene','Resíduos','Cobertura','Peptídeos','Únicos',*[f'{c} {l}' for c in C for l in ['Cobertura','Peptídeos','Únicos']],'IDs'],
           'matriz':['ID','Acesso','Proteína','Família','Sequências',*B],'mapa':['ID','Acesso','Proteína','Família','Sequências',*B]}
    for k,h in files.items():table(D/(n+'_'+k+'.tsv'),h,tab[k])
    table(D/(n+'_membros.tsv'),['ID','Acesso','Nome completo','Gene','Representante','Resíduos','Cobertura','Peptídeos','Únicos'],members)
    tab['completos']=len(heat)
    tab['contrastes']=[[ids[r['grupo']],r['contraste'],*[float(r[x]) for x in ('log2FC_local','log2FC_direta','log2FC_alinhada','q_local','q_direta','q_alinhada')],'Sim' if r['tres_q_menores_005_e_mesmo_sentido']=='True' else 'Não'] for r in read(root/'concordancia.tsv')]
    tab['pca']=[[r['biologica'],float(r['PC1']),float(r['PC2']),float(r['pct_PC1']),float(r['pct_PC2'])] for r in read(root/'local/pca.tsv')]
    print(n,[(k,len(v)) for k,v in tab.items() if type(v)==list],summary,'completos',len(heat),flush=True)
    (D/(n+'.json')).write_text(json.dumps(tab,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':
    for n in ('sage','ampliado'):process(n)
