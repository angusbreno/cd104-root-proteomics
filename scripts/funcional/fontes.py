"""Fontes públicas por organismo. Nenhum espectro, acesso do ensaio ou peptídeo é enviado."""
import gzip,json,hashlib,subprocess,sys,time
from urllib.parse import urlencode
from datetime import datetime,timezone
from pathlib import Path
F=Path('bancos/funcional')
F.mkdir(parents=True,exist_ok=True)
def get(name,url,kind=''):
    p=F/name;meta=p.with_suffix(p.suffix+'.json')
    if p.exists() and meta.exists():
        x=json.loads(meta.read_text())
        if x['url']!=url or hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:raise ValueError(name)
        return
    tmp=p.with_suffix(p.suffix+'.part')
    if kind=='go' and p.exists():
        tmp=p
        headers=''
    else:
        if 'kegg.jp' in url:time.sleep(0.65)
        print('baixando',name,flush=True)
        headers=subprocess.run(['curl','--fail','-sSL','--proto','=https','--retry','3','--retry-delay','4','--max-time','900','--connect-timeout','40','-D','-','-o',str(tmp),url],text=True,capture_output=True)
        if headers.returncode:raise RuntimeError(headers.stderr)
        headers=headers.stdout
    versions=[l.strip() for l in headers.splitlines() if l.lower().startswith(('x-uniprot-release','x-total-results'))]
    if kind=='up':
        with gzip.open(tmp,'rt') as z:
            assert z.readline().startswith('Entry\t')
            n=sum(1 for r in z)
        assert n=={'trigo':130674,'SmR1':4732,'tribo':869}[name.split('.')[0]], (name,n)
        assert '2026_04' in str(versions)
    if kind=='go':
        versions=[tmp.open().readline(),tmp.read_text().splitlines()[1]]
        assert '2026-07-26' in versions[1]
    assert tmp.stat().st_size>40 and not tmp.read_bytes()[:5].startswith(b'<')
    if tmp!=p:tmp.replace(p)
    meta.write_text(json.dumps(dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),utc=datetime.now(timezone.utc).isoformat(),version=versions),indent=2)+'\n')
    print(name,p.stat().st_size,versions,flush=True)
if __name__=='__main__':
 if 'go' in sys.argv:
    get('go-basic.obo','https://current.geneontology.org/ontology/go-basic.obo','go')
    for name,q in [('SmR1','proteome:UP000000329'),('tribo','taxonomy_id:147389 AND reviewed:true'),('trigo','proteome:UP000019116')]:
        fields='accession,organism_id,gene_names,xref_geneid,xref_kegg,ec,go_f,go_p,go_c,cc_subcellular_location,xref_refseq,reviewed,organism_name,length'
        get(name+'.tsv.gz','https://rest.uniprot.org/uniprotkb/stream?'+urlencode(dict(query=q,fields=fields,format='tsv',compressed='true')),'up')
 if 'kegg' in sys.argv:
    paths=['info/kegg','info/taes','info/hse','info/hvg','list/pathway','get/br:br08901/json']+[route+'/'+o for o in ('hse','taes','hvg') for route in ['link/ko','link/pathway','list/pathway']]+['list/ko','conv/uniprot/taes','conv/uniprot/hse','conv/ncbi-geneid/taes','conv/ncbi-geneid/hvg','list/taes']
    for route in paths+['conv/uniprot/hvg']:
        try:get(route.replace('/','_').replace(':','_')+'.txt','https://rest.kegg.jp/'+route)
        except Exception as e:print(route,str(e),flush=True)

