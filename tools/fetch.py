"""Download, authenticate against the versioned hashes and restore CD104 data."""
import argparse, csv, hashlib, os, shutil, tempfile, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(2**20), b''): h.update(chunk)
    return h.hexdigest()

def restore(z, member, base):
    path = (base/member.filename).resolve()
    if base.resolve() not in path.parents or member.is_dir():
        raise ValueError(member.filename)
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            with z.open(member) as src: shutil.copyfileobj(src, f, 2**20)
            f.close()
            # The released report points at the pre-publication location of the atlas.
            # Map that link only. Never alter scientific tables or spectra.
            if member.filename == 'resultados/interpretacao.md':
                tmp.write_bytes(tmp.read_bytes().replace(
                    b'../outputs/01a26c48-7951-7003-9fb3-df7e65ade99c/CD104.html',
                    b'../docs/index.html'))
            if path.exists():
                if digest(tmp)!=digest(path): raise ValueError('Existing file differs: '+str(path))
            else: tmp.replace(path)
        finally: tmp.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--run',help='e.g. B1_3')
    modes.add_argument('--all',action='store_true',help='18 runs + full analysis + references')
    modes.add_argument('--processed',action='store_true',help='analysis + references')
    modes.add_argument('--audit',action='store_true',help='standalone validation only')
    p.add_argument('--offline',type=Path,help='Directory containing downloaded ZIPs')
    p.add_argument('--dest',type=Path,default=ROOT)
    p.add_argument('--rebuild-zip',action='store_true',help='repackage RAW for legacy inventory checks (with --all)')
    args=p.parse_args()
    if args.rebuild_zip and not args.all:p.error('requires --all')
    with (ROOT/'metadata/assets.tsv').open() as f:
        data={r['file']:r for r in csv.DictReader(f,delimiter='\t')}
    target=args.dest.resolve()
    names=['Analysis-CD104.zip','References-CD104.zip']
    if args.all:names+=sorted(n for n in data if n.startswith('CD104_'))
    if args.run:names=['CD104_'+args.run+'.zip']
    if args.audit:
        names=['Validacao_CD104.zip']
        target=target/'review'
    with tempfile.TemporaryDirectory() as temp:
        for name in names:
            if name not in data:p.error('Unknown asset. See metadata/runs.tsv')
            row=data[name]
            path=(args.offline or Path(temp))/name
            print(name,flush=True)
            if not args.offline:
                with urllib.request.urlopen(row['url'],timeout=180) as response,path.open('wb') as f:
                    shutil.copyfileobj(response, f, 2**20)
            if path.stat().st_size!=int(row['bytes']) or digest(path)!=row['sha256']:
                raise ValueError('Integrity error: '+name)
            with zipfile.ZipFile(path) as z:
                for member in z.infolist():restore(z,member,target)
            if not args.offline:path.unlink()
    if args.rebuild_zip:
        dst=target/'originais/MSRaizCD104extraído.zip'
        dst.parent.mkdir(exist_ok=True)
        if dst.exists():
            print('Preserving existing ZIP. Use scripts/validar.py to verify its contents.')
            return
        with (ROOT/'metadata/runs.tsv').open() as f,zipfile.ZipFile(dst,'x',allowZip64=True) as z:
            for row in csv.DictReader(f,delimiter='\t'):
                rel=row['raw_path']
                z.write(target/rel,rel)
    print('Verified and restored to',target)
if __name__=='__main__':main()
