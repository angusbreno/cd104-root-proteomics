"""Converte em paralelo os RAW que já passaram pela conferência de CRC na extração."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv, json, os, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
for k,d in [('HOME','.cache/home'),('TMPDIR','.cache/tmp')]:
    (ROOT/d).mkdir(exist_ok=True,parents=True)
    os.environ[k]=str(ROOT/d)
os.environ.update(DOTNET_CLI_TELEMETRY_OPTOUT="1",DOTNET_NOLOGO="1")
OUT=Path("resultados/mzML")
LOG=Path("resultados/logs")
for p in (OUT,LOG): p.mkdir(exist_ok=True,parents=True)

def valid(raw):
    dest=OUT/(raw.stem+'.mzML')
    meta=OUT/(raw.stem+'-metadata.json')
    if not (dest.exists() and meta.exists() and dest.stat().st_size>4096): return False
    with dest.open('rb') as f:
        start=f.read(262144)
        f.seek(-512,2)
        end=f.read().strip()
    if not end.endswith(b'</indexedmzML>'): return False
    metadata=json.loads(meta.read_text())
    counts=[int(x["value"]) for x in metadata["MsData"] if x["name"] in ("Number of MS1 spectra","Number of MS2 spectra")]
    return len(counts)==2 and min(counts)>0 and f'<spectrumList count="{sum(counts)}"'.encode() in start

def convert(row):
    raw=Path(row["arquivo"])
    if raw.stat().st_size!=int(row['tamanho_bytes']): raise ValueError(raw.name)
    if not valid(raw):
        with (LOG/(raw.stem+'.log')).open('w') as runlog:
            subprocess.run(['dotnet','--roll-forward','Major','ferramentas/thermo/ThermoRawFileParser.dll',
                        f'-i={raw}',f'-o={OUT}','-f=2','-m=0'],stdout=runlog,stderr=subprocess.STDOUT,check=True)
        if not valid(raw): raise RuntimeError(f'Conferir mzML de {raw}')
    print(time.strftime('%H:%M:%S'),raw.name,"mzML OK",flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aguardar",action="store_true",help="Acompanhar inventário até chegar aos 18 arquivos")
    args=parser.parse_args()
    pending={}
    last=time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        while True:
            with open("inventario_RAW.tsv",encoding="utf-8") as f:
                rows=list(csv.DictReader(f,delimiter='\t'))
            for row in rows:
                if row['arquivo'] not in pending:
                    pending[row['arquivo']]=pool.submit(convert,row)
                    last=time.monotonic()
            for x in pending.values():
                if x.done():x.result()
            if not args.aguardar or len(pending)>=18: break
            if time.monotonic()-last>1400: raise TimeoutError("Inventário sem alteração")
            time.sleep(6)
        for x in pending.values():x.result()
