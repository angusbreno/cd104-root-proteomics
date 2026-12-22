"""Reconstrói os FASTA e audita as sequências da edição local do UniProt, sem rede."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
import csv
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
TRIBE = "taxonomy_id:147389 AND reviewed:true"
STRAIN = "proteome:UP000000329"
CANON = set("ACDEFGHIKLMNPQRSTVWY")


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def hashfile(path):
    return sha256(path.read_bytes()).hexdigest()


@dataclass(frozen=True)
class Entry:
    header: str
    seq: str
    id: str
    taxid: int
    reviewed: bool
    fragment: bool

    @property
    def other(self):
        return "".join(sorted(set(self.seq) - CANON))

    @property
    def organism(self):
        return self.header.split(" OS=", 1)[1].split(" OX=", 1)[0]


def parse(path):
    op = gzip.open if path.suffix == ".gz" else open
    with op(path, "rt", encoding="utf-8") as src:
        text = src.read()
    check(text.startswith(">"), "FASTA inválido: " + str(path))
    result = {}
    for record in text[1:].rstrip().split("\n>"):
        head, *lines = record.splitlines()
        status, acc, _ = head.split(" ", 1)[0].split("|")
        seq = "".join(lines).upper()
        check(status in {"sp", "tr"} and acc and acc not in result, head)
        check(seq and not set(seq) - CANON - set("XBZJUO"), "Sequência inválida " + acc)
        taxid = int(re.search(r" OX=(\d+)\b", head)[1])
        result[acc] = Entry(head, seq, acc, taxid, status == "sp", "(Fragment)" in head)
    return result


def priority(record):
    # Apenas escolhe o cabeçalho dentro de um conjunto de sequências idênticas.
    return (record.taxid != 4565, not record.reviewed, record.fragment, record.id)


def deduplicate(records):
    groups = defaultdict(list)
    for rec in records:
        groups[rec.seq].append(rec)
    return sorted((sorted(g, key=priority) for g in groups.values()), key=lambda g:g[0].id)


def write_fasta(path, records):
    tmp = path.with_suffix(".fasta.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as out:
        for rec in records:
            out.write(">" + rec.header + "\n")
            for i in range(0, len(rec.seq), 60):
                out.write(rec.seq[i:i+60] + "\n")
    loaded = parse(tmp)
    check(list(loaded.values()) == records, "Falha ao reler " + path.name)
    check(len(set(x.seq for x in records)) == len(records), "Sequência duplicada " + path.name)
    tmp.replace(path)


def write_tsv(path, cols, rows):
    with path.open("w", encoding="utf-8", newline="") as out:
        w = csv.writer(out, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fontes", type=Path, default=ROOT/"fontes")
    ap.add_argument("--saida", type=Path, default=ROOT)
    ap.add_argument("--local", type=Path, default=ROOT.parent/"uniprotkb_herbaspirillum_seropedicae_2026_12_09.fasta")
    args = ap.parse_args()
    src, out = args.fontes, args.saida
    manifest = json.loads((src/"uniprot.json").read_text())
    counts = manifest["contagens"]
    for name, meta in manifest["fontes"].items():
        check(hashfile(src/name) == meta["sha256"], "Falha de integridade em " + name)
        check(meta["cabecalhos"].get("x-uniprot-release") == manifest["release"], name)
    tribe = json.loads((src/"taxonomia_147389.json").read_text())
    check((tribe["taxonId"], tribe["rank"], tribe["scientificName"]) == (147389,"tribe","Triticeae"), "Tribo incorreta")
    info = json.loads((src/"UP000000329.json").read_text())
    check(info["taxonomy"]["taxonId"] == 757424 and info["strain"] == "SmR1", "Estirpe incorreta")
    plant = parse(src/"Triticeae_revisadas.fasta.gz")
    bacteria = parse(src/"SmR1.fasta.gz")
    check(len(plant) == counts[TRIBE] and len(bacteria) == counts[STRAIN], "Download incompleto")
    check(all(x.taxid == 757424 for x in bacteria.values()), "Outra estirpe no banco de SmR1")
    check(not set(plant).intersection(bacteria), "Conflito de identificadores")
    with gzip.open(src/"Triticeae_revisadas.tsv.gz","rt",encoding="utf-8") as f:
        metadata = list(csv.DictReader(f, delimiter="\t"))
    check(len(metadata) == len(plant) and {r["Entry"] for r in metadata} == set(plant), "FASTA e TSV divergentes")
    for row in metadata:
        x = plant[row["Entry"]]
        check(row["Reviewed"] == "reviewed" and x.reviewed, x.id)
        check(int(row["Organism (ID)"]) == x.taxid, x.id)
        check("147389 (tribe)" in row["Taxonomic lineage (Ids)"].split(", "), x.id)
        check(bool(row["Fragment"]) == x.fragment, x.id)
    pg = deduplicate(plant.values())
    bg = deduplicate(bacteria.values())
    p, b = [g[0] for g in pg], [g[0] for g in bg]
    check(not {x.seq for x in p}.intersection(x.seq for x in b),
          "Sequência inter-reinos compartilhada. Revisar atribuição antes de combinar.")
    br = [x for x in b if x.reviewed]
    out.mkdir(parents=True, exist_ok=True)
    qc = out/"auditoria"
    qc.mkdir(exist_ok=True)
    outputs = {"banco_final.fasta":p, "SmR1.fasta":b,
               "banco_final_SmR1.fasta":p+b, "banco_final_SmR1_so_revisadas.fasta":p+br}
    report = {"uniprot":manifest["release"], "plantas":{
        "consulta":TRIBE, "entradas":len(plant), "taxids":len({x.taxid for x in plant.values()}),
        "trigo_4565_entradas":sum(x.taxid==4565 for x in plant.values()),
        "trigo_4565_sequencias":sum(x.taxid==4565 for x in p),
        "grupos_identicos":sum(len(g)>1 for g in pg),
        "grupos_multitaxon":sum(len({x.taxid for x in g})>1 for g in pg),
        "duplicatas_removidas":len(plant)-len(p), "sequencias_unicas":len(p),
        "fragmentos_entrada":sum(x.fragment for x in plant.values()),
        "fragmentos_representantes":sum(x.fragment for x in p),
        "sequencias_com_ambiguidade":sum(bool(x.other) for x in p)},
        "bacteria":{"consulta":STRAIN,"entradas":len(bacteria),"sequencias_unicas":len(b),
                    "revisadas":len(br)}, "arquivos":{}}
    for name, rows in outputs.items():
        write_fasta(out/name, rows)
        report["arquivos"][name] = {"quantidade":len(rows), "sha256":hashfile(out/name)}
    write_tsv(qc/"correspondencias.tsv",
              ["grupo","acesso_uniprot","representante","taxid","organismo","revisada","fragmento",
               "comprimento","residuos_ambiguos","acessos_no_grupo","taxids_no_grupo","sha256_sequencia"],
              ((kind,x.id,g[0].id,x.taxid,x.organism,int(x.reviewed),int(x.fragment),len(x.seq),x.other,
                len(g),",".join(map(str,sorted({v.taxid for v in g}))),sha256(x.seq.encode()).hexdigest())
               for kind,gs in [("Triticeae",pg),("SmR1",bg)] for g in gs for x in g))
    write_tsv(qc/"duplicatas_vegetais.tsv",
              ["representante","acesso_agrupado","taxid_representante","taxid_agrupado","comprimento"],
              ((g[0].id,x.id,g[0].taxid,x.taxid,len(x.seq)) for g in pg for x in g[1:]))
    write_tsv(qc/"especies_vegetais.tsv", ["taxid","organismo","entradas","sequencias_distintas_no_taxon",
                                           "cabecalhos_representantes"],
              ((taxid, os, len(ids),len({x.seq for x in ids}),sum(x.taxid==taxid for x in p))
               for taxid,os in sorted({(x.taxid,x.organism) for x in plant.values()})
               for ids in [[x for x in plant.values() if x.taxid==taxid and x.organism==os]]))
    if args.local.is_file():
        local = parse(args.local)
        status = {i:("fora_da_referencia" if i not in bacteria else
                     "identica" if x.seq == bacteria[i].seq else "divergente") for i,x in local.items()}
        report["bacteria"]["arquivo_local"] = {"nome":args.local.name,"sha256":hashfile(args.local),
            "resultados":dict(Counter(status.values())), "ausentes_no_local":len(set(bacteria)-set(local))}
        write_tsv(qc/"comparacao_SmR1_local.tsv",["acesso_uniprot","taxid","organismo","comparacao_com_referencia"],
                  ((i,x.taxid,x.organism,status[i]) for i,x in local.items()))
    (qc/"resumo.json").write_text(json.dumps(report, indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(report,indent=2,ensure_ascii=False))


if __name__ == "__main__":
    main()
