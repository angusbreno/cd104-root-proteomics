"""Confere exclusividade contra TODOS os alvos. Extrai a área dos candidatos bacterianos separadamente."""
from collections import defaultdict,deque
from pathlib import Path
from evidencias import read,table,il
from buscar import fasta
from sinal_local import spectra,area,residues,W,P
from time import strftime

def match_all(peps,ref):
    nxt=[{}];fail=[0];out=[[]]
    for p in peps:
        k=0
        for c in p:
            if c not in nxt[k]:
                nxt[k][c]=len(nxt);nxt.append({});fail.append(0);out.append([])
            k=nxt[k][c]
        out[k].append(p)
    q=deque(nxt[0].values())
    while q:
        r=q.popleft()
        for c,k in nxt[r].items():
            q.append(k)
            t=fail[r]
            while t and c not in nxt[t]:t=fail[t]
            fail[k]=nxt[t].get(c,0);out[k].extend(out[fail[k]])
    for h,s in fasta(ref):
        tag=h.split()[0];acc=tag.split('|')[1] if '|' in tag else tag
        k=0
        for j,c in enumerate(il(s)):
            while k and c not in nxt[k]:k=fail[k]
            k=nxt[k].get(c,0)
            for p in out[k]:
                yield [p,acc,j-len(p)+2,j+1]

def main():
    base=Path('resultados/apresentacao')
    names=['sage','ampliado']
    peps=set();bact=defaultdict(list)
    for n in names:
        root=Path('resultados')/n/'analise'
        for r in read(root/'psm_filtrados.tsv'):
            if r['atribuicao'] not in ['planta','candidato_SmR1']:continue
            peps.add(il(r['sequencia']))
            if r['atribuicao']=='candidato_SmR1':
                bact[r['corrida']].append((n,r))
    print(strftime('%T'),len(peps),'sequências',flush=True)
    table(base/'posicoes.tsv',['IL','acesso','inicio','fim'],match_all(peps,Path('bancos/contraprova/busca_ampliada.fasta')))
    print(strftime('%T'),'Mapeamento concluído',flush=True)
    rows=[]
    for q in read(root/'qc.tsv'):
        run=q['corrida']
        if run not in bact:continue
        t,ms,ms2=spectra(Path('resultados/mzML')/q['arquivo'],set())
        used=set()
        for n,r in bact[run]:
            f=r['peptidoforma'];z=int(r['carga']);k=(n,r['grupo'],f,z)
            if k in used:continue
            used.add(k)
            result=area(t,ms,P+(sum(residues(f))+W)/z,z,60*float(r['rt_min']))
            rows.append([n,run,r['grupo'],il(r['sequencia']),f+'/'+str(z),result[0] if result else 'NA',r['scan']])
        del ms
        print(strftime('%T'),run,len(used),flush=True)
    table(base/'xic_bacterias.tsv',['busca','corrida','grupo','IL','forma','area','scan'],rows)
if __name__=='__main__':main()
