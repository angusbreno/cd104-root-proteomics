"""Baixa apenas dados públicos do UniProt em uma pasta de fontes versionadas."""
import argparse
import gzip
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode

API = "https://rest.uniprot.org/"
BASE = Path(__file__).resolve().parents[1]
PLANTAS = "taxonomy_id:147389 AND reviewed:true"
BACTERIA = "proteome:UP000000329"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for chunk in iter(lambda: src.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, path):
    # Não enviar sequências do laboratório. As consultas são públicas e constantes.
    result = subprocess.run(["curl", "-fsSL", "--retry", "4", "--retry-delay", "5",
                             "--connect-timeout", "30", "--max-time", "1200",
                             "--proto", "=https", "-D", "-", "-o", str(path), url],
                            check=True, stdout=subprocess.PIPE, text=True)
    headers = {}
    for line in result.stdout.splitlines():
        key, _, value = line.partition(":")
        if key.lower() in {"x-uniprot-release", "x-uniprot-release-date", "x-total-results"}:
            headers[key.lower()] = value.strip()
    return headers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=BASE / "fontes")
    folder = parser.parse_args().destino.resolve()
    folder.mkdir(exist_ok=True, parents=True)
    def endpoint(kind, query, **kwargs):
        return API + "uniprotkb/" + kind + "?" + urlencode(dict(query=query, **kwargs))

    urls = {
        "taxonomia_147389.json": API + "taxonomy/147389",
        "taxonomia_4564.json": API + "taxonomy/4564",
        "UP000019116.json": API + "proteomes/UP000019116",
        "UP000000329.json": API + "proteomes/UP000000329",
        "SmR1.fasta.gz": endpoint("stream", BACTERIA, format="fasta", compressed="true"),
        "Triticeae_revisadas.tsv.gz": endpoint("stream", PLANTAS, format="tsv", compressed="true",
                             fields="accession,reviewed,organism_id,organism_name,lineage_ids,fragment"),
        "Triticeae_revisadas.fasta.gz": endpoint("stream", PLANTAS, format="fasta", compressed="true"),
    }
    manifest = folder / "uniprot.json"
    if manifest.exists():
        data = json.loads(manifest.read_text())
    else:
        data = {"fontes": {}, "contagens": {}}
    data["fontes"] = {k:v for k,v in data["fontes"].items() if k in urls}
    data["contagens"] = {}
    for query in (PLANTAS, BACTERIA, "proteome:UP000019116", "taxonomy_id:4565 AND reviewed:true"):
        url = endpoint("search", query, size=1, format="tsv", fields="accession")
        headers = fetch(url, "/dev/null")
        release = headers["x-uniprot-release"]
        if data.setdefault("release", release) != release:
            raise RuntimeError("Mudou a versão do UniProt. Use uma nova pasta em --destino.")
        data["data_release"] = headers["x-uniprot-release-date"]
        data["contagens"][query] = int(headers["x-total-results"])
    print(data["release"], data["contagens"], flush=True)
    for name, url in urls.items():
        target = folder / name
        meta = data["fontes"].get(name)
        if meta and meta["url"] == url and target.is_file() and sha256(target) == meta["sha256"]:
            continue
        tmp = folder / (name + ".part")
        print("Baixando", name, flush=True)
        headers = fetch(url, tmp)
        if headers.get("x-uniprot-release", data["release"]) != data["release"]:
            raise RuntimeError("Versões UniProt incompatíveis")
        if name.endswith(".gz"):
            with gzip.open(tmp, "rb") as fh:
                first = fh.readline()
                if not first.startswith(b"Entry\t" if ".tsv." in name else b">"):
                    raise ValueError("Formato inesperado em " + name)
                while fh.read(1048576):
                    pass
        else:
            json.loads(tmp.read_text())
        if target.exists() and sha256(target) != sha256(tmp):
            raise RuntimeError(f"Já existe uma versão diferente de {target}. Use --destino.")
        tmp.replace(target)
        data["fontes"][name] = {"url": url, "bytes": target.stat().st_size,
                                "sha256": sha256(target), "cabecalhos": headers,
                                "baixado_em_utc": datetime.now(timezone.utc).isoformat()}
        manifest.with_suffix(".tmp").write_text(json.dumps(data, indent=2) + "\n")
        manifest.with_suffix(".tmp").replace(manifest)


if __name__ == "__main__":
    main()
