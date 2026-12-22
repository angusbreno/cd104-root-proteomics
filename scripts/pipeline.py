"""Análise CD104 local e reprodutível. A execução padrão usa os 18 arquivos."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import time
import csv

from converter import ROOT, valid, LOG
from conferir_raw import main as check_raw
from buscar import run
from contraprova import prepare, search
from evidencias import process
from resumir import summary
from sinal_local import process_xic
from concordancia import concordance

def announce(*args):
    print(time.strftime('%H:%M:%S'),*args,flush=True)

def command(*args):
    subprocess.run([sys.executable,'-B',*args],check=True)

def stats(name):
    dest=Path("resultados")/name/"analise"
    with (LOG/(name+"_comparar.log")).open("w") as out:
        for script in ("comparar.R", "nitrogenio.R", "robustez.R"):
            subprocess.run(["ferramentas/estatistica/bin/Rscript","--vanilla","scripts/"+script,str(dest)],
                           stdout=out,stderr=subprocess.STDOUT,check=True)
    print((LOG/(name+"_comparar.log")).read_text(),flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--aguardar-conversao',action='store_true',help='Aguardar extração e conversão que já estejam em andamento')
    parser.add_argument('--apenas-estatistica',action='store_true',help='Reanalisar saídas do Sage já existentes')
    parser.add_argument('--modo',choices=['ambos','revisado','ampliado'],default='ambos')
    args=parser.parse_args()
    os.environ['OPENBLAS_NUM_THREADS']='1'
    if args.aguardar_conversao:
        before=time.monotonic()
        last=(-1,-1)
        while True:
            with open('inventario_RAW.tsv') as f: paths=[Path(x['arquivo']) for x in csv.DictReader(f,delimiter='\t')]
            state=(len(paths),sum(valid(p) and 'Processing completed 0 errors' in (LOG/(p.stem+'.log')).read_text() for p in paths))
            if state!=last:announce("RAW e mzML",state)
            if state==(18,18):break
            if time.monotonic()-before>2700:raise TimeoutError("Faltam aquisições")
            last=state
            time.sleep(8)
    if not args.apenas_estatistica:
        announce('Validando os RAW')
        check_raw()
        if not args.aguardar_conversao:command('scripts/converter.py')
        command('bancos/scripts/gerar.py')
    for name in ['sage','ampliado']:
        if (args.modo=='ampliado' and name=='sage') or (args.modo=='revisado' and name=='ampliado'):continue
        if not args.apenas_estatistica:
            announce('Busca em',name)
            if name=='sage':run(False)
            else:
                prepare()
                search('ampliado',False)
        announce('Checando evidências e calculando os contrastes',name)
        process(name)
        process_xic(name)
        stats(name)
        summary(name)
        concordance(name)
        announce('Concluído',name)
    if args.modo=='ambos':
        command('scripts/conferir_nif.py')

if __name__=='__main__':main()
