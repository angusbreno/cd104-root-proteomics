"""Busca conjunta com Sage. O piloto é separado dos resultados globais."""
import csv, hashlib, os, sys, json, subprocess
from pathlib import Path
from converter import ROOT,OUT,LOG,valid

def fasta(path):
    for chunk in path.read_text().strip().split('>')[1:]:
        head,*lines=chunk.strip().splitlines()
        yield head,''.join(lines)

def targets():
    contaminant=Path("bancos/fontes/contaminants_2026_01.fasta")
    if hashlib.sha256(contaminant.read_bytes()).hexdigest()!="bfa25172681ea8960e3b67d5119cc0b1a464fe69074fb8d66b025a8fc5366a86":
        raise ValueError("Rever a versão dos contaminantes")
    base=Path("bancos/banco_final_SmR1.fasta")
    metadata=json.loads(Path('bancos/auditoria/resumo.json').read_text())
    if hashlib.sha256(base.read_bytes()).hexdigest()!=metadata['arquivos'][base.name]['sha256']:
        raise ValueError("Versão do banco combinado não confere")
    out=Path('bancos/busca_com_contaminantes.fasta')
    seen=set()
    with out.with_suffix('.tmp').open('w') as f:
        for source,tag in [(base,''),(contaminant,'CONTAM_')]:
            for ix,(head,seq) in enumerate(fasta(source),1):
                if seq in seen: raise ValueError("Sequência repetida: "+head)
                seen.add(seq)
                if tag:head=f'{tag}{ix:04d} '+head
                f.write(">"+head+"\n")
                for j in range(0,len(seq),60): f.write(seq[j:j+60]+'\n')
    out.with_suffix('.tmp').replace(out)
    print(len(seen),"alvos com contaminantes",flush=True)

def run(pilot):
    targets()
    with open('inventario_RAW.tsv',encoding='utf-8') as f:
        raws=[Path(x['arquivo']) for x in csv.DictReader(f,delimiter='\t')]
    if pilot: raws=raws[:1]
    elif len(raws)!=18 or len(set(raws))!=18:raise ValueError('São necessárias 18 aquisições distintas')
    for raw in raws:
        if not valid(raw):raise ValueError("mzML incompleto: "+str(raw))
    os.environ['RAYON_NUM_THREADS']='6'
    dest=Path("resultados")/('piloto' if pilot else 'sage')
    dest.mkdir(exist_ok=True,parents=True)
    with (LOG/(dest.name+'.log')).open('w') as logfile:
        subprocess.run(["ferramentas/sage/sage","--disable-telemetry-i-dont-want-to-improve-sage",
                       "--batch-size","1","-o",str(dest),"configuracao/sage.json",
                       *[str(OUT/(r.stem+'.mzML')) for r in raws]],stdout=logfile,stderr=subprocess.STDOUT,check=True)
    settings=json.loads((dest/'results.json').read_text())
    print("Digestão efetiva:",settings['database']['enzyme'])
    if settings['database']['enzyme'].get('restrict')=='P':raise ValueError('Restrição de prolina ativa')
    print("Resultados em",dest)

if __name__=='__main__':
    if sys.argv[1:] not in [[],['--piloto']]: raise SystemExit("Opção opcional: --piloto")
    run('--piloto' in sys.argv)
