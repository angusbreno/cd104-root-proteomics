"""Confere os 18 RAW do projeto CD104. Não converte espectros nem executa buscas."""
import csv
from hashlib import sha256
from pathlib import Path
import re
import zlib

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "MSRaizCD104extraído"
# Relação dos arquivos na pasta compartilhada. O último número é o sufixo do arquivo original.
GROUPS = {"CN_B": {"B1": (3,4), "B3": (3,5), "B4": (3,4)},
          "SN_A": {"A1": (3,4), "A3": (3,4), "A4": (3,4)},
          "SNI_C": {"C1": (3,4), "C2": (5,6), "C4": (3,4)}}


def verify(path, row):
    if path.stat().st_size != int(row["tamanho_bytes"]):
        raise ValueError(f"Tamanho divergente em {path.name}")
    h, crc = sha256(), 0
    with path.open("rb") as f:
        header = f.read(512 * 1024)
        if not header.startswith(b"\x01\xa1" + "Finnigan".encode("utf-16le")):
            raise ValueError(f"Assinatura RAW não reconhecida em {path.name}")
        f.seek(0)
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
            crc = zlib.crc32(block, crc)
    if h.hexdigest() != row["sha256"] or format(crc, "08x") != row["crc32_zip"]:
        raise ValueError(f"Checksum divergente em {path.name}")
    return header


def method(header):
    # Extrai só o texto do método embarcado nos arquivos deste estudo. Não é um leitor de scans.
    marker = "Scan Event Details:".encode("utf-16le")
    pos = header.find(marker)
    if pos < 0:
        raise ValueError("Texto do método não encontrado no cabeçalho")
    txt = header[pos:].decode("utf-16le","ignore").split("\x00",1)[0]
    scan = txt.split("Lock Masses:")[0]
    def value(expr):
        match = re.search(expr, scan, re.MULTILINE)
        if not match:
            return "NA"
        return match[1].strip()
    return [value(r"^ *1: *([^\r\n]+)"), value(r"^ *2: *([^\r\n]+)"),
            value(r"Activation Type: *([A-Za-z]+)"),
            value(r"repeated for top (\d+) peaks"),
            value(r"Isolation Width: *([\d.]+)"),
            value(r"Normalized Coll\. Energy: *([\d.]+)"),
            sha256(scan.strip().encode()).hexdigest()]


def main():
    with (ROOT/"inventario_RAW.tsv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f,delimiter="\t"))
    expected = {(group, bio, str(tech)) for group, d in GROUPS.items()
                for bio, pair in d.items() for tech in pair}
    found = {(r["condicao"],r["replica_biologica"],r["sufixo_tecnico_original"]) for r in rows}
    if len(rows) != len(expected) or found != expected:
        raise ValueError(f"Inventário incompleto ou divergente. Faltam {sorted(expected-found)}")
    files = {p.relative_to(ROOT).as_posix() for p in RAW.glob("*/*") if p.suffix.lower()==".raw"}
    if len(files) != len(rows) or files != {r["arquivo"] for r in rows}:
        raise ValueError("A lista de RAW em disco difere do inventário")
    if len({r["sha256"] for r in rows}) != len(rows):
        raise ValueError("Há aquisições com conteúdo idêntico. Conferir as réplicas.")
    result = []
    for row in rows:
        path = ROOT/row["arquivo"]
        suffix = "_" + row["replica_biologica"] + "_" + row["sufixo_tecnico_original"]
        if path.parent.name != row["condicao"] or not path.stem.endswith(suffix):
            raise ValueError("Rótulo incompatível com o nome de arquivo " + path.name)
        result.append([row["arquivo"], *method(verify(path, row))])
    with (ROOT/"metodos_RAW.tsv").open("w",encoding="utf-8",newline="") as out:
        w = csv.writer(out,delimiter="\t",lineterminator="\n")
        w.writerow(["arquivo","evento_1","evento_2","ativacao","top_n","largura_isolamento",
                    "energia_colisao_normalizada","sha256_bloco_eventos"])
        w.writerows(result)
    print(f"{len(rows)} RAW distintos, com tamanho, assinatura, CRC32 e SHA-256 verificados.")
    print(f"{len({r[-1] for r in result})} bloco(s) de eventos distintos.")
    for event in sorted({tuple(r[1:-1]) for r in result}):
        print(*event,sep=" | ")


if __name__ == "__main__":
    main()
