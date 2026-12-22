# CD104 wheat root proteomics

**Study conception and scientific leadership · Marise Fonseca dos Santos, Universidade Federal do Paraná**

[**Abrir o painel**](https://angusbreno.github.io/cd104-root-proteomics/)　·　[**Artigo em PDF**](docs/article.pdf)　·　[**Word editável**](manuscript/CD104.docx)　·　[**Dados brutos e análises**](https://github.com/angusbreno/cd104-root-proteomics/releases/tag/v1.0.0)

[Manuscript](manuscript/article.md) · [Supplementary methods](manuscript/S1-methods.md) · [Reproduction guide](REPRODUCIBILITY.md) · [Planilha](docs/downloads/Proteomica_CD104.xlsx) · [Protocolo em português](PROTOCOL.pt-BR.md) · [Estudos propostos](manuscript/validation-plan.pt-BR.md)

> **Concepção e liderança científica de Marise Fonseca dos Santos (UFPR).** O artigo em inglês está disponível para revisão dos pesquisadores. O estudo reanalisa os mesmos dados da dissertação de Alessandro Augusto Gonzalez. Breno Santos cuida da publicação técnica no GitHub.

This is a reanalysis of the **same 18 acquisitions** from the [2021 UFPR master's dissertation by Alessandro Augusto Gonzalez](https://acervodigital.ufpr.br/handle/1884/76553), supervised by Marise Fonseca dos Santos. Breno Santos maintains the technical publication on GitHub on behalf of the study lead.

**Em português** · Os arquivos grandes estão em [Releases](https://github.com/angusbreno/cd104-root-proteomics/releases/tag/v1.0.0). Cada pacote por injeção contém o RAW original, o mzML correspondente e os metadados. A [lista de amostras para baixar](metadata/README.md) traz links individuais. A [validação](resultados/validacao/LEIA-ME.md) permite conferir os resultados sem repetir a busca.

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

## Figures and evidence

[Figure 1 · Nitrogenase spectra](manuscript/figure-1.png) · [Figure 2 · Independent pools](manuscript/figure-2.png) · [Venn identities](docs/downloads/Venn_com_identidades.pdf) · [Heat map](docs/downloads/Mapa_completo.pdf) · [Additional figures](docs/downloads/Figuras_CD104.pdf) · [TSV bundle](docs/downloads/Dados_CD104.zip)

![Individual root pools for the pyruvate kinase and aspartate aminotransferase groups](manuscript/figure-2.png)

Every point represents one root pool. These two groups were selected after inspecting the data. Shared peptides preclude attribution to a particular isoform. See [the three methods](resultados/funcional/perfil_c.tsv) and [the limits of interpretation](manuscript/S1-methods.md).

## Obtain the data

[Release manifest](metadata/assets.tsv) · [SHA-256](metadata/SHA256SUMS) · [SDRF-Proteomics](metadata/CD104.sdrf.tsv) · [Instrument methods](metodos_RAW.tsv) · [Validation targets](resultados/validacao/esperado.json)

From a clone, choose one of the following. Python 3.11 or later verifies archive integrity before extraction.

```sh
python3 tools/fetch.py --audit
python3 tools/fetch.py --run C1_3
python3 tools/fetch.py --processed
python3 tools/fetch.py --all --rebuild-zip
```

The audit bundle is self-contained in `review/`. Run `python3 -B review/scripts/validacao/conferir.py`. Full reanalysis needs the analysis and sequence archives as well as the run files. The 21 released ZIPs total 10,292,133,811 bytes. The GitHub-generated source archives contain the tracked files only.

## Attribution

Please cite the original dissertation and identify the version and search used. All research claims remain subject to investigator review. The [PRIDE preparation record](metadata/PRIDE.md) lists the staged data. No ProteomeXchange accession has been assigned to this reanalysis. Third-party databases and tools remain subject to their source terms.
