"""Stage native files and a checksum inventory locally. No upload or submission."""
from pathlib import Path
import argparse, csv, shutil, subprocess, sys
from fetch import ROOT,digest
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('dest',type=Path)
p.add_argument('--data',type=Path,default=ROOT)
args=p.parse_args()
base=args.data.resolve()
dest=args.dest.resolve()
dest.mkdir(parents=True,exist_ok=True)
items=[]
def add(source,kind,name=None,expected=None):
    target=dest/kind/(name or source.name)
    target.parent.mkdir(exist_ok=True)
    if not target.exists():
        # Make an independent copy, using the platform's copy optimisation where available.
        if sys.platform == 'darwin':
            subprocess.run(['/bin/cp','-c',str(source),str(target)],check=True)
        else:
            shutil.copyfile(source,target)
    key=digest(target)
    if key!=(expected or digest(source)):raise ValueError(target)
    items.append([kind,target.name,target.stat().st_size,key])
with (ROOT/'metadata/runs.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        add(base/row['raw_path'],'RAW',expected=row['sha256_raw'])
        add(base/row['mzml_path'],'PEAK',expected=row['sha256_mzml'])
for db in ['sage','ampliado']:
    for key in ['results.sage.tsv','lfq.tsv','results.json']:
        add(base/'resultados'/db/key,'ANALYSIS',db+'_'+key)
    add(base/'configuracao'/(db+'.json'),'SETTINGS')
for db in ['busca_com_contaminantes.fasta','contraprova/busca_ampliada.fasta']:
    add(base/'bancos'/db,'FASTA')
for name in ['ampliado_unico_contrastes','ampliado_unico_proteinas','ampliado_unico_modelo']:
    add(base/'resultados/apresentacao'/(name+'.tsv'),'ANALYSIS')
add(ROOT/'metadata/CD104.sdrf.tsv','EXPERIMENTAL_DESIGN')
with (dest/'inventory.tsv').open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n')
    w.writerow(['local_folder','file','bytes','sha256'])
    w.writerows(items)
print(len(items),'files staged. Confirm reanalysis status and metadata with PRIDE before deposit.')
