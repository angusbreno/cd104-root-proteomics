"""Controle independente com o proteoma de referência de trigo. Não altera o banco revisado."""
import argparse, json, gzip, hashlib, os, subprocess, csv
from pathlib import Path
from buscar import ROOT, targets, OUT, LOG, valid

def prepare():
    source=Path('bancos/contraprova/UP000019116.fasta.gz')
    if hashlib.sha256(source.read_bytes()).hexdigest()!='3f4166ebb73fc3af27c3caee25a8dfd4bd700b9ab21dea0e8bfea6db48423192':
        raise ValueError('Conferir versão do proteoma de trigo')
    targets()
    seqs={}
    aliases=[]
    n=0
    for fn in [Path('bancos/busca_com_contaminantes.fasta'),source]:
        with (gzip.open(fn,'rt') if fn==source else fn.open()) as f:
            for record in f.read().strip().split('>')[1:]:
                head,*lines=record.splitlines()
                seq=''.join(lines)
                if fn==source:
                    n+=1
                    if ' OX=4565 ' not in head:raise ValueError(head)
                if seq in seqs:
                    aliases.append((head.split()[0],seqs[seq].split()[0]))
                else: seqs[seq]=head
    if n!=130674 or len({h.split()[0] for h in seqs.values()})!=len(seqs):
        raise ValueError('Checar cobertura e acessos')
    dest=source.parent/'busca_ampliada.fasta'
    with dest.open('w') as out:
        for seq,head in seqs.items():
            out.write('>'+head+'\n')
            for i in range(0,len(seq),60):out.write(seq[i:i+60]+'\n')
    with (source.parent/'aliases.tsv').open('w') as out:
        out.write('original\trepresentante\n')
        for a,b in aliases:out.write(a+'\t'+b+'\n')
    print('Total de sequências ampliado',len(seqs),'duplicatas',len(aliases),flush=True)
    for mode in ('ampliado','restrito'):
        s=json.loads(Path('configuracao/sage.json').read_text())
        if mode=='ampliado':s['database']['fasta']=str(dest)
        s['database']['max_variable_mods']=2
        s['database']['enzyme']['max_len']=30
        s['database']['enzyme']['missed_cleavages']=0
        s['max_fragment_charge']=2
        s['database']['peptide_max_mass']=4000
        Path('configuracao/'+mode+'.json').write_text(json.dumps(s,indent=2)+'\n')

def search(mode,pilot):
    with open('inventario_RAW.tsv',encoding='utf-8') as f:
        raws=[Path(x['arquivo']) for x in csv.DictReader(f,delimiter='\t')]
    if pilot:raws=raws[:1]
    elif len(raws)!=18 or len(set(raws))!=18: raise ValueError('Esperados 18 RAW')
    if not all(valid(x) for x in raws):raise ValueError("mzML pendente")
    dest=Path('resultados')/(('piloto_' if pilot else '')+mode)
    dest.mkdir(parents=True,exist_ok=True)
    os.environ['RAYON_NUM_THREADS']='4' if pilot else '8'
    with (LOG/(dest.name+'.log')).open('w') as log:
        subprocess.run(['ferramentas/sage/sage','--disable-telemetry-i-dont-want-to-improve-sage',
                '--batch-size','1','-o',str(dest),'configuracao/'+mode+'.json',
                *[str(OUT/(x.stem+'.mzML')) for x in raws]], stdout=log,stderr=subprocess.STDOUT,check=True)
    print('Concluído',dest,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--piloto',action='store_true')
    args=p.parse_args()
    prepare()
    for mode in ['restrito','ampliado']:search(mode,args.piloto)
