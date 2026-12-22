"""Uma sequência exclusiva por acesso. Todos os contadores usam as sequências sem modificação e com I/L equiparadas."""
from dados import D,read,table,meta,uniq,cov,pos,agg,B,C,st,math,il,json,Counter,Path,defaultdict
def run(name):
    root=Path('resultados')/name/'analise'
    shifts={x['corrida']:float(x['ajuste_log2']) for x in read(root/'local/normalizacao.tsv')}
    obj=json.loads((D/(name+'.json')).read_text())
    groups={r[1]:r for r in obj['grupos'] if r[10]>0}
    assert len(groups)==sum(r[10]>0 for r in obj['grupos'])
    ps=defaultdict(lambda:defaultdict(set));seq=defaultdict(lambda:defaultdict(Counter))
    for r in read(root/'psm_filtrados.tsv'):
        if r['atribuicao'] not in ('planta','candidato_SmR1'):continue
        p=il(r['sequencia'])
        for a in r['grupo'].split(';'):
            if a in groups:
                ps[a][r['biologica']].add(p)
                if uniq(p,a):seq[a][p][r['sequencia']]+=1
    signals=defaultdict(lambda:defaultdict(lambda:defaultdict(lambda:defaultdict(list))))
    def put(g,p,form,run,val):
        if g not in groups or not uniq(p,g) or val in ('NA',''):return
        assert p in ps[g][run.split('_')[0]]
        signals[g][form][p][run.split('_')[0]].append(math.log2(float(val))-shifts[run])
    for r in read(root/'lfq_local.tsv'):
        for run in shifts:put(r['grupo'],r['sequencia_IL'],r['peptidoforma'],run,r[run])
    for r in read(D/'xic_bacterias.tsv'):
        if r['busca']==name:put(r['grupo'],r['IL'],r['forma'],r['corrida'],r['area'])
    result=[];byrep=[];bycond=[];rel=[];seqlist=[];detail=[];stat=[]
    for a,r in groups.items():
        length=meta[a][0]
        peps=set.union(*[ps[a][b] for b in B])
        up={p for p in peps if uniq(p,a)}
        assert up==set(seq[a]) and len(up)==r[10]
        raw=defaultdict(lambda:defaultdict(list));ctr=defaultdict(lambda:defaultdict(list))
        for form,pp in signals[a].items():
            for p,rr in pp.items():
                med=st.median([st.mean(z) for z in rr.values()])
                for b,z in rr.items():
                    raw[b][p].append(st.mean(z))
                    if len(rr)>=3:ctr[b][p].append(st.mean(z)-med)
        areas=[2**st.median([st.median(z) for z in raw[b].values()]) if raw[b] else None for b in B]
        prof=[st.median([st.median(z) for z in ctr[b].values()]) if ctr[b] else None for b in B]
        cnt=[len(ps[a][b]&up) for b in B]
        totals=[sum(t>0 for t in cnt[j:j+3]) for j in (0,3,6)]
        region=lambda k:'+'.join(c for c,n in zip(C,totals) if n>=k) or 'Fora'
        metrics=[]
        for j in range(0,9,3):
            subset=set.union(*(ps[a][b] for b in B[j:j+3]))
            metrics.extend([totals[j//3],len(subset),len(subset&up),cov(a,subset)/length if subset else None])
        obs=['B','A','C']
        qn=[sum(x is not None for x in areas[j:j+3]) for j in range(0,9,3)]
        result.append([a,r[2],r[3],r[4],*agg(areas),cov(a,peps)/length,len(peps),len(up),region(2),region(1),*totals,*qn,cov(a,up)/length,length,r[14],r[0]])
        byrep.append([a,r[0],*areas,*cnt])
        bycond.append([a,r[0],*metrics])
        rel.append([a,r[0],r[2],*prof])
        if r[3]=='Planta':
            stat.append([a,r[0],*prof])
        for p,counts in seq[a].items():
            seqlist.append([a,r[0],counts.most_common()[0][0],r[3],*[sum(p in ps[a][b] for b in B if b[0]==k) for k in C],sum(counts.values()),p])
    fields=['Acesso','Proteína','Origem','Família','B normalizada','A normalizada','C normalizada','Cobertura','Peptídeos','Únicos','Venn 2 de 3','Venn 1 de 3','B n ID','A n ID','C n ID','B n área','A n área','C n área','Cob. únicos','Resíduos','Gene','ID']
    for k,headers,rows in [('proteinas',fields,result),('intensidades',['Acesso','ID',*B,*[b+' únicos' for b in B]],byrep),('evidencia',['Acesso','ID',*[f'{c} {u}' for c in C for u in ['n ID','Peptídeos','Únicos','Cobertura']]],bycond),('relativas',['Acesso','ID','Proteína',*B],rel),('sequencias',['Acesso','ID','Sequência','Origem','n B','n A','n C','Espectros','Sequência IL'],seqlist),('modelo',['Acesso','ID',*B],stat)]:
        table(D/(name+'_unico_'+k+'.tsv'),headers,rows)
    totals={}
    for origin in ['Planta','SmR1']:
        for limit in [2,1]:
            v=Counter(r[12-limit] for r in result if r[2]==origin)
            totals[origin+str(limit)]={k:v[k] for k in ['B','A','C','B+A','B+C','A+C','B+A+C','Fora']}
    print(name,totals,'sequências',len(seqlist))
    noNA=[r for r in stat if None not in r[2:] and st.stdev(r[2:])>0]
    top=sorted(noNA,key=lambda r:(-st.stdev(r[2:]),r[0]))[:24]
    def z(x):return [(i-st.mean(x))/st.stdev(x) for i in x]
    plot=[[r[0],r[1],groups[r[0]][2],*z(r[2:])] for r in top]
    plot.sort(key=lambda r:(max(range(3),key=lambda k:sum(r[3+k*3:6+k*3])),sum(r[6:9]),r[0]))
    print(len(noNA),'completas variáveis')
    table(D/(name+'_unico_mapa.tsv'),['Acesso','ID','Proteína',*B],plot)
    tab=dict(proteinas=result,intensidades=byrep,evidencia=bycond,relativas=rel,sequencias=seqlist,mapa=plot,venn=totals,completos=len(noNA))
    (D/(name+'_unico.json')).write_text(json.dumps(tab,ensure_ascii=False,allow_nan=False))
if __name__=='__main__':
    for n in ['sage','ampliado']:run(n)
