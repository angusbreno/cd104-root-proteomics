"""Preserva impressão digital dos RAW, dos mzML e os picos observados dos espectros de nitrogenase."""
import csv,hashlib,sys,json
from pathlib import Path
from collections import defaultdict
from sinal_local import spectra
D=Path('resultados/validacao'); D.mkdir(exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def rows(p):return csv.DictReader(open(p),delimiter='\t')
def main():
    want=defaultdict(set)
    for banco in ['ampliado','sage']:
        for r in rows('resultados/'+banco+'/analise/nitrogenase_espectros.tsv'):want[r['corrida']].add(int(r['scan']))
    peaks={}; records=[]
    for r in rows('inventario_RAW.tsv'):
        raw=Path(r['arquivo']); run=r['replica_biologica']+'_'+r['sufixo_tecnico_original']
        mz=Path('resultados/mzML')/(raw.stem+'.mzML')
        a=sha(raw); b=sha(mz)
        if a!=r['sha256'] or raw.stat().st_size!=int(r['tamanho_bytes']):raise RuntimeError('RAW divergente '+run)
        records.append([run,str(raw),a,str(mz),b])
        print(run,len(want[run]),'MS2',flush=True)
        if want[run]:
            t,ms,ms2=spectra(mz,want[run])
            for scan,(x,y,rt) in ms2.items():peaks[run+'#'+str(scan)]=[rt,list(x),list(y)]
            del ms,ms2
    with (D/'originais.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['corrida','RAW','SHA_RAW','mzML','SHA_mzML']);w.writerows(records)
    (D/'picos_nif.json').write_text(json.dumps(peaks,sort_keys=True,separators=(',',':'),allow_nan=False))
    print('Conferidos',len(records),'pares e',len(peaks),'espectros únicos')
if __name__=='__main__':main()

