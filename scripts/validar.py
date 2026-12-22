"""Checagens locais dos resultados já calculados do estudo, sem refazer a busca."""
from pathlib import Path
import csv,json,zipfile,math
from collections import Counter
from evidencias import read, il
from sinal_local import residues,W

def test(name):
    root=Path('resultados')/name
    a=root/'analise'
    qc=list(read(a/'qc.tsv'))
    assert len(qc)==18 and len({r['corrida'] for r in qc})==18
    assert len({r['biologica'] for r in qc})==9 and set(Counter(r['biologica'] for r in qc).values())=={2}
    assert len({r['condicao'] for r in qc})==3
    meta=json.loads((root/'results.json').read_text())
    assert meta['database']['enzyme']['restrict'] is None and meta['database']['generate_decoys']
    assert meta['deisotope']==False and len(meta['mzml_paths'])==18
    nr={r['arquivo']:r['corrida'] for r in qc}
    seq=set();masses={}
    for r in read(a/'psm_filtrados.tsv'):
        key=(r['corrida'],r['scan'])
        assert max(float(r[x]) for x in ['q_psm','q_peptideo','q_conjunto'])<=.01
        assert key not in seq
        seq.add(key)
        if r['atribuicao']=='planta' or r['genes'] in ('nifH','nifD','nifK'):
            masses.setdefault(r['peptidoforma'],sum(residues(r['peptidoforma']))+W)
    assert len(seq)==sum(int(x['total']) for x in qc)
    maxerr=0
    with (root/'results.sage.tsv').open() as f:
        header=next(f).strip().split('\t')
        ix=[header.index(k) for k in ('peptide','filename','scannr','rank','label','calcmass')]
        for line in f:
            fields=line.split('\t')
            pep,fn,sc,rk,lab,m=[fields[k] for k in ix]
            key=(nr[fn],sc.split('scan=')[-1])
            if key not in seq:continue
            assert rk=='1' and lab=='1'
            seq.remove(key)
            if pep in masses:maxerr=max(maxerr,1e6*abs(masses[pep]-float(m))/float(m))
    assert not seq and maxerr<1
    for d in ['direta','alinhada','local','sem_plastidios']:
        g=list(read(a/d/'global.tsv'))
        pairs=list(read(a/d/'comparacoes.tsv'))
        assert len(pairs)==3*len(g) and all(int(x['sequencias_quantificadas'])>=2 and min(int(x['n_'+c]) for c in ('CN_B','SN_A','SNI_C'))>=2 for x in g)
        assert all(0<=float(x['q_BH_conjunto'])<=1 and float(x['IC95_inf'])<=float(x['log2FC'])<=float(x['IC95_sup']) for x in pairs)
    print(name,'OK. Erro máximo de recálculo das massas em ppm',round(maxerr,4))
def main():
    with zipfile.ZipFile('originais/MSRaizCD104extraído.zip') as z:
        expected={Path(r['arquivo']).name:(int(r['tamanho_bytes']),int(r['crc32_zip'],16)) for r in read('inventario_RAW.tsv')}
        assert {Path(i.filename).name:(i.file_size,i.CRC) for i in z.infolist()}==expected and len(expected)==18
    for name in ('sage','ampliado'):test(name)
    n=json.loads(Path('resultados/nitrogenase_concordancia.json').read_text())
    assert set(n)=={'nifH','nifD','nifK'}
    for g,d in n.items():
        assert d['concordantes_com_isotopo_e_fragmentacao']<=min(d[k]['espectros'] for k in ('sage','ampliado'))
        print(g,'peptídeos concordantes',d['sequencias_concordantes'])
if __name__=='__main__':main()
