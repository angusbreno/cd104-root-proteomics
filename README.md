# CD104 wheat root proteomics

**Study conception and scientific leadership · Marise Fonseca dos Santos, Universidade Federal do Paraná**

[Interactive atlas · Português](https://angusbreno.github.io/cd104-root-proteomics/) · [Original spectra and search results](https://github.com/angusbreno/cd104-root-proteomics/releases/tag/v1.0.0) · [Workbook](docs/downloads/Proteomica_CD104.xlsx) · [Protocolo em português](PROTOCOL.pt-BR.md)

This is a reanalysis of the **same 18 acquisitions** from the [2021 UFPR master's dissertation by Alessandro Augusto Gonzalez](https://acervodigital.ufpr.br/handle/1884/76553), supervised by Marise Fonseca dos Santos. Breno Santos maintains the technical publication on GitHub on behalf of the study lead.

**Em português** · Os arquivos grandes estão em [Releases](https://github.com/angusbreno/cd104-root-proteomics/releases/tag/v1.0.0). Cada pacote por injeção contém o RAW original, o mzML correspondente e os metadados. A [lista de amostras](metadata/runs.tsv) traz links individuais. A [validação](resultados/validacao/LEIA-ME.md) permite conferir os resultados sem repetir a busca.

## Study design

Twenty-one-day root samples of *Triticum aestivum* cv. CD104 were collected after culture in sucrose-free MS medium. Each independent sample pooled roots from six plants to meet the required extraction mass. There were three pools per condition and two technical injections per pool.

| Condition | Medium nitrogen | SmR1 inoculation | Independent pools |
|---|---|---|---|
| B · CN_B | Supplied | No | B1, B3, B4 |
| A · SN_A | Omitted | No | A1, A3, A4 |
| C · SNI_C | Omitted | Yes | C1, C2, C4 |

C versus A isolates the treatment difference under N omission. A versus B addresses N omission among uninoculated plants. C versus B changes two factors. All six C injections preceded A and B. A run-order effect cannot be excluded.

## Evidence and interpretation

- [Protein-level evidence](resultados/apresentacao/ampliado_unico_proteinas.tsv) includes 502 plant and 285 bacterial candidate accessions with at least one sequence unique to the expanded reference. [Shared groups](resultados/apresentacao/ampliado_sem_exclusivos.tsv) are kept separately.
- [Three contrasts](resultados/apresentacao/ampliado_unico_contrastes.tsv) cover 187 eligible plant accessions. [Biological dispersion](manuscript/pool_variation.tsv) describes the 139 complete profiles. [Functional annotation](resultados/funcional/LEITURA.md) and [exploratory groups](resultados/funcional/perfil_c.tsv) use distinct evidence rules.
- [Nitrogenase evidence](resultados/validacao/intersecao_nif.tsv) includes 139 spectra representing 22 sequences for NifH, NifD and NifK in C. Protein detection does not establish enzyme activity, nitrogen fixation rate or nitrogen transfer to wheat.

## Obtain the data

[Release manifest](metadata/assets.tsv) · [SHA-256](metadata/SHA256SUMS) · [SDRF-Proteomics](metadata/CD104.sdrf.tsv) · [Instrument methods](metodos_RAW.tsv) · [Validation targets](resultados/validacao/esperado.json)

From a clone, choose one of the following. Python 3.9 or later verifies archive integrity before extraction.

```sh
python3 tools/fetch.py --audit
python3 tools/fetch.py --run C1_3
python3 tools/fetch.py --processed
python3 tools/fetch.py --all --rebuild-zip
```

The audit bundle is self-contained in `review/`. Run `python3 -B review/scripts/validacao/conferir.py`. Full reanalysis needs the analysis and sequence archives as well as the run files. The 21 released ZIPs total 10,292,133,811 bytes. The GitHub-generated source archives contain the tracked files only.

## Attribution

Please cite the original dissertation and identify the version and search used. All research claims remain subject to investigator review. The project has no assigned ProteomeXchange accession. Third-party databases and tools remain subject to their source terms.
