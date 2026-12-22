"""Pacote portátil com ordem, datas e permissões normalizadas. Preserva os resultados estáticos."""
from pathlib import Path
import hashlib,zipfile,json,sys,shutil
O=Path('docs/downloads')
files={}
def add(p,k=None):
    x=Path(p)
    assert x.is_file(),x
    files[k or str(x)]=x
for n in ['inventario_RAW.tsv','metodos_RAW.tsv','bancos/contraprova/busca_ampliada.fasta','bancos/contraprova/aliases.tsv','bancos/busca_com_contaminantes.fasta','bancos/banco_final.fasta','bancos/SmR1.fasta','bancos/fontes/uniprot.json','resultados/nitrogenase_concordancia.json','resultados/nitrogenase_sequencias.tsv']:add(n)
for glob in ['configuracao/*.json','bancos/auditoria/*.tsv','scripts/*.py','scripts/*.R','scripts/apresentacao/*.py','scripts/apresentacao/*.R','scripts/funcional/*.py','scripts/funcional/*.json','scripts/validacao/*.py','scripts/validacao/*.R','resultados/validacao/*','resultados/apresentacao/*.tsv','resultados/funcional/*.tsv','resultados/funcional/*.md','bancos/funcional/*.txt.json','bancos/funcional/*.gz.json','bancos/funcional/*.obo.json']:
    for p in Path('.').glob(glob):
        if p.is_file():add(p)
for p in ['SmR1.tsv.gz','tribo.tsv.gz','trigo.tsv.gz','go-basic.obo']:add('bancos/funcional/'+p)
for db in ['sage','ampliado']:
    dest=Path('resultados')/db
    for p in ['results.sage.tsv','results.json','analise/psm_filtrados.tsv','analise/lfq_local.tsv','analise/local/normalizacao.tsv','analise/qc.tsv','analise/nitrogenase_espectros.tsv','analise/ordem_de_aquisicao.tsv','analise/concordancia.tsv','analise/versoes_R.txt']:add(dest/p)
add('resultados/validacao/LEIA-ME.md','LEIA-ME.md')
for method in ('local','direta','alinhada'):
    for name in ('comparacoes.tsv','robustez.tsv','abundancia_relativa_log2.tsv'):
        add(Path('resultados/ampliado/analise')/method/name)
add('resultados/funcional/portal.json')
add('README.md','guia_projeto.md')
add('resultados/apresentacao/LEIA-ME.md')
def sha(b):return hashlib.sha256(b).hexdigest()
out=O/'Validacao_CD104.zip'
def put(name,b):
    z=zipfile.ZipInfo(name,(2026,12,12,0,0,0))
    z.create_system=3;z.external_attr=0o100644<<16;z.compress_type=zipfile.ZIP_DEFLATED
    zp.writestr(z,b,compresslevel=4)
manifest=[]
with zipfile.ZipFile(out.with_suffix('.part'),'w') as zp:
    for name,p in sorted(files.items()):
        b=p.read_bytes();manifest.append(sha(b)+'  '+name+'\n');put(name,b)
    put('SHA256SUMS',''.join(manifest).encode())
out.with_suffix('.part').replace(out)
h=sha(out.read_bytes())
(O/'SHA256SUMS.txt').write_text(''.join((h if p==out else sha(p.read_bytes()))+'  '+p.name+'\n' for p in sorted(O.iterdir()) if p.suffix in ('.xlsx','.zip','.html','.pdf')))
print(h,len(manifest),out.stat().st_size)
if '--testar' in sys.argv:
    with zipfile.ZipFile(out) as z:
        assert z.testzip() is None
        z.extractall('.cache/validacao_externa')

