# Reproducing the CD104 analysis

Run commands from the root of a fresh clone. Use Python 3.11 or newer for the audit. Preserve the released files when comparing results from another software or database version.

## 1 · Review without repeating searches

```sh
python3 -B tools/fetch.py --audit
cd review
python3 -B scripts/validacao/conferir.py
python3 -B scripts/apresentacao/perfil_c.py --conferir
Rscript --vanilla scripts/validacao/modelo.R
cd ..
```

The audit ZIP is about 154 MB. Python checks 179 file hashes, filters, uniqueness, Venn membership, annotations and fragment evidence. The second script tests consistency across three quantifications. R with limma and statmod refits 187 omnibus tests, 561 contrasts with intervals, 534 functional tests and PCA of 139 complete profiles. The comparison uses numeric tolerances. See [expected output](resultados/validacao/esperado.json) and the [validation guide](resultados/validacao/LEIA-ME.md). Keep Python assertions enabled.

## 2 · Restore the data

```sh
python3 -B tools/fetch.py --all --rebuild-zip
python3 -B scripts/validar.py
python3 -B scripts/validacao/conferir.py --originais
```

Allow at least 30 GB free for temporary and expanded files, plus space for new searches. The original RAW bytes and names are preserved. The optional new ZIP recreates member names, sizes and CRCs for the historical checker. Its container bytes and timestamps can differ.

For one injection use `python3 tools/fetch.py --run B1_3`. For native analysis and databases without spectra use `python3 tools/fetch.py --processed`. A full restore accepts identical files and stops on differing files. To use downloaded ZIPs with [GitHub CLI](https://cli.github.com/manual/gh_release_download), run

```sh
gh release download v1.0.0 --repo angusbreno/cd104-root-proteomics --pattern '*.zip' --dir archives
python3 -B tools/fetch.py --all --offline archives --rebuild-zip
```

[Release inventory](metadata/assets.tsv) records size, SHA-256 and URL. [Runs](metadata/runs.tsv) lists checksums of each RAW and mzML. Each ZIP also includes acquisition metadata JSON. The [SDRF](metadata/CD104.sdrf.tsv) maps primary host sample to RAW basename, with SmR1 encoded in treatment. Biological replicate numbering is within condition. Technical indices follow injection time. Raw filename suffixes are preserved separately.

## 3 · Reprocess in a separate working copy

Use the [protocol](PROTOCOL.pt-BR.md) for step-specific commands, [Supplement S1](manuscript/S1-methods.md) for adaptations and [table guide](resultados/apresentacao/LEIA-ME.md) for accession analysis. Reprocessing replaces derived files.

- [ThermoRawFileParser](https://github.com/CompOmics/ThermoRawFileParser) ARM64 2.0.0-dev used .NET 10.0.9. Place the distribution under `ferramentas/thermo/` with ThermoRawFileParser.dll there. RAW access depends on vendor components. The converter reuses valid mzML files. To test reconversion, move the restored mzML folder aside in the working copy.
- [Sage](https://github.com/lazear/sage/releases/tag/v0.14.7) release 0.14.7 reported 0.14.6 internally. Place the executable at `ferramentas/sage/sage`. See [smaller search](configuracao/sage.json) and [expanded search](configuracao/ampliado.json).
- R 4.5.3, limma 3.68.5 and statmod 1.5.2 were used. The [explicit environment](configuracao/R_osx_arm64.lock) targets macOS arm64. The driver expects `ferramentas/estatistica/bin/Rscript`. With micromamba installed use `micromamba create -p "$PWD/ferramentas/estatistica" -f configuracao/R_osx_arm64.lock` on that platform.
- Run `python3 -B scripts/pipeline.py` for core searches and models. Add `--apenas-estatistica` to reuse searches. Local areas still require mzML. For [presentation scripts](resultados/apresentacao/LEIA-ME.md), set `export PYTHONPATH="$PWD/scripts"`.
- The reference ZIP includes sequence inputs, audit tables, GO and UniProt annotations and hashes/URLs for KEGG sources. Bulk KEGG service responses are excluded. Derived tables and tests work offline. For live annotation check [usage conditions](https://www.kegg.jp/kegg/rest/) and retrieve permitted responses with `python3 scripts/funcional/fontes.py kegg` in a separate copy. Compare source hashes. KEGG may change.

## 4 · Manuscript and visual materials

```sh
python3 -B tools/dispersion.py
python3 -B tools/figures.py
python3 -B tools/manuscript.py
```

The first script uses the standard library. The others require Pillow with Arial or DejaVu Sans fonts and python-docx. The source is [article.md](manuscript/article.md). The PDF was rendered from Word format using LibreOffice. Layout may vary with font installation. Regenerating the workbook uses the environment-specific @oai/artifact-tool module. It is optional for all scientific checks. The data tables are also supplied as TSV.

The [static atlas](docs/index.html) runs offline in a modern browser. Downloads are embedded. External publications and GitHub links require connectivity. The animations illustrate hypotheses without assigning likelihoods. To refresh the atlas after restoring the JSONs, use `PYTHONPATH="$PWD/scripts" python3 -B scripts/apresentacao/pagina.py`. Test with Playwright and Chromium using `node scripts/apresentacao/testar.mjs`. Scientific descriptions require review if inputs change.

## Verification boundary

An isolated extraction passed the hash checks, statistical refit and selection tests. A separate full restoration with regenerated RAW container passed the inventory, mass and spectrum checks. All 21 GitHub asset digests matched local SHA-256 values. These tests establish computational consistency. Reusing spectra cannot supply new biological replication, resolve acquisition order or demonstrate nitrogen transfer.
