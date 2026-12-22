"""Distingue listas de candidatos por peptídeo e equivalência observacional entre acessos."""
from collections import defaultdict,Counter
from publicar_dados import D,lire
from evidencias import table
import json
def generate(n):
    d=json.loads((D/(n+'.json')).read_text())
    m=defaultdict(list);names={}
    for r in lire(n+'_membros.tsv'):
        a=r['Acesso'];m[r['ID']].append(a);names[a]=r['Nome completo']
    single={r[0] for r in d['acessos'] if r[7]}
    org={r[0]:r[2] for r in d['acessos']}
    obs={r[2].replace('I','L') for r in d['peptideos']}
    evidence=defaultdict(set)
    for r in lire('posicoes.tsv'):
        if r['IL'] in obs and r['acesso'] in names:evidence[r['acesso']].add(r['IL'])
    eq=defaultdict(list)
    for a in names:
        assert evidence[a]
        eq[tuple(sorted(evidence[a]))].append(a)
    same={p:sorted(aa) for p,aa in eq.items() if len(aa)>1}
    eqrows=[]
    for i,(key,rr) in enumerate(sorted(same.items(),key=lambda t:(-len(t[0]),min(t[1]))),1):
        assert not set(rr)&single
        eqrows.append([('E' if n=='ampliado' else 'F')+str(i).zfill(4),org[rr[0]],names[rr[0]],len(rr),len(key),rr[0],', '.join(rr),', '.join(key)])
    rows=[];members=[]
    for r in d['grupos']:
        if r[10]:continue
        ls=sorted(m[r[0]]); supported=sorted(set(ls)&single)
        patterns=len({tuple(sorted(evidence[a])) for a in ls})
        kind='Acesso isolado' if len(ls)==1 else ('Mesmo perfil' if patterns==1 else 'Perfis diferentes')
        rows.append([r[0],r[3],names[r[1]],len(ls),r[9],r[10],len(supported),kind,r[1],r[8],*r[5:8],', '.join(ls),', '.join(supported) or None])
        for a in ls:members.append([r[0],a,names[a],a in single,len(evidence[a])])
    for o in ('Planta','SmR1'):
        multi=[r for r in rows if r[1]==o and r[3]>1]
        print(n,o,'listas',len(multi),'sem únicos em outros grupos',sum(r[6]==0 for r in multi),'perfis idênticos',sum(r[7]=='Mesmo perfil' for r in multi),'classes',sum(r[1]==o for r in eqrows),'acessos indistinguíveis',sum(r[3] for r in eqrows if r[1]==o))
    if n=='ampliado':
        print('T0698',next(r for r in rows if r[0]=='T0698'))
        print([(r[:5],r[6][:125])for r in eqrows if 'A0A2X0S1W6' in r[6]])
    rows.sort(key=lambda r:(r[3]==1,r[6]!=0,r[1],-r[4],r[0]))
    table(D/(n+'_sem_exclusivos.tsv'),['Grupo','Origem','Descrição do representante','Acessos','Peptídeos','Únicos no grupo','Acessos com único em outro grupo','Perfil','Representante','Cobertura do representante','B norm.','A norm.','C norm.','Membros','Com único fora'],rows)
    table(D/(n+'_indistinguiveis.tsv'),['Classe','Origem','Descrição de exemplo','Acessos','Peptídeos observados','Exemplo','Membros','Sequências IL'],eqrows)
    table(D/(n+'_evidencia_externa.tsv'),['Grupo','Acesso','Nome','Único fora','Sequências compatíveis no estudo'],members)
    (D/(n+'_grupos.json')).write_text(json.dumps({'grupos':rows,'classes':eqrows},ensure_ascii=False))
if __name__=='__main__':
    for n in ['ampliado','sage']:generate(n)
