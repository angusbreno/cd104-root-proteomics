# Supplementary Methods S1 · CD104 root proteomics

[Manuscript and numbered bibliography](article.md) · [Protocol in Portuguese](../PROTOCOL.pt-BR.md) · [Original thesis, sections 4.1 and 4.4–4.9](https://acervodigital.ufpr.br/xmlui/bitstream/handle/1884/76553/R%20-%20D%20-%20ALESSANDRO%20AUGUSTO%20GONZALEZ.pdf?isAllowed=y&sequence=1)

## Scope and provenance

The study lead confirmed that the files correspond to the same experiment described in reference 1. The present work reprocesses proteomic data only. The dissertation's additional phenotypic observations were not joined to the protein matrix. Each result below can be traced to the [run map](../metadata/runs.tsv). This document differentiates reported procedures, instrument records and reanalysis decisions. It makes no claim that these analytical choices are unprecedented.

### Biological material and analytical platform

The material was *Triticum aestivum* cv. CD104. Seedlings were transferred individually to sucrose-free MS medium. The dissertation reports a 14 h light period at 25 ± 2 °C. SmR1 was added to the C treatment after 24 h. Day 21 after transfer corresponds to 20 days after inoculation. In each independent pool, the roots of six plants were collected together and combined to reach approximately 0.5 g. The study lead confirmed the rationale and contemporaneous sampling within each pool. Neither the six plants nor the duplicate injections constitute independent replicates of the pool. Root light exposure or greening was reported by the team. It was not measured as a covariate.

The extraction reported in section 4.4 adapted Vasconcelos et al. [4] by omitting PVPP. Tissue ground under liquid nitrogen underwent extraction in a pyridine, thiourea and SDS buffer with protease inhibitors, followed by precipitation in trichloroacetic acid and cold acetone. Protein was assayed by BCA. For mass spectrometry, the preparative SDS-PAGE run stopped once the sample entered the resolving gel. The dissertation describes in-gel DTT reduction, iodoacetamide alkylation, trypsin digestion and StageTip C18 cleanup according to ICC/Fiocruz procedures 116 and 119 (section 4.7 and annexes in [1]). We did not repeat sample preparation.

The reported EASY-nLC 1000 used a 15 cm × 75 µm C18 column, 3 µm particles, 250 nL/min and a 120 min 5–40% acetonitrile gradient with 0.1% formic acid and 5% DMSO. The dissertation reports 60,000 MS1 resolution and 90 s dynamic exclusion. All 18 [method blocks](../metodos_RAW.tsv) agree on FTMS profile m/z 300–1,800, ion-trap centroid CID, top 10, isolation width 2 m/z and normalised collision energy 35. The thesis reports m/z 300–2,000. We used the recorded range. The difference does not identify an operator error or a difference between treatments.

## Changes relative to the 2021 analysis

| Step | Dissertation [1] | Reanalysis |
| --- | --- | --- |
| Search engine | PatternLab for Proteomics 5.1 | Sage [7], release 0.14.7 reporting 0.14.6 internally. No MaxQuant results entered these tables. |
| Sequence space | April 2021 Chinese Spring and SmR1 database | UniProt release 2026_04, reconstructed reviewed Triticeae, full SmR1, common contaminants and a separately expanded wheat reference. |
| Cleavage | Semi-specific matches permitted, up to two missed cleavages | Fully specific after K/R including before P. Two missed cleavages for the smaller search and zero for the expanded search. |
| Tolerance | 35 ppm precursor, 0.4 Da fragment | ±10 ppm precursor, ±0.5 Da b/y fragments. Isotope offsets 0, +1, +2. |
| Chemical modifications | Fixed carbamidomethyl-C, variable oxidation-M, phosphorylation-S/T/Y and HexNAc-S/T | Retained fixed C (+57.021464 Da) and variable M (+15.994915 Da). Added variable **protein** N-terminal acetylation (+42.010565 Da). Omitted phosphorylation and HexNAc. These runs do not test their absence or site occupancy. |
| Inference | Parsimony, unique peptides and a two-of-three biological presence rule | Report all accession sets, unique accessions, equivalence classes and group ambiguity separately. Show both one-of-three and two-of-three detection. |
| Area | XIC at 20 ppm, preferred charge, at least six points | Local isotope-supported extraction with a 5 ppm window plus two Sage-based sensitivity analyses. |
| Statistics | Pairwise PatternLab T-Fold and Venn comparisons | Joint three-level model, moderated omnibus and pairwise tests, explicit multiplicity families and sensitivity checks. |
| Annotation | Blast2GO and homology-based annotation using several species | Versioned UniProt GO, GO Slim and organism-aware KEGG links. Membership and overrepresentation are distinguished. |

The earlier MaxQuant parameter description informed the pilot. The historical FASTA was unavailable. The reconstructed FASTA is documented by its inputs and checksums, without a claim of byte identity to that historical file. See the [PatternLab methods paper](https://doi.org/10.1038/nprot.2015.133) for the software family and reference 1 for the settings actually reported.

## Sequence space and error controls

1. Reviewed Triticeae (taxonomy 147389) contained 869 entries. Collapsing identical full amino acid strings removed 74 copies, leaving 795 representatives. Wheat headers received priority in ties. Distinct fragments were retained. The alias tables retain alternative identifiers. Exact sequence collapsing precedes I/L equivalence.
2. SmR1 proteome UP000000329 supplied 4,732 sequences. Fifty-five historical local records outside that set were excluded. A strictly reviewed bacterial filter would leave two entries and omit the nitrogenase targets. The reviewed-only combined FASTA is provided separately for inspection. Adding 387 [contaminant sequences](https://github.com/maxperutzlabs-ms/perutz-ms-contaminants) gave 5,914 targets.
3. The second search added UP000019116 (Chinese Spring). Of 130,674 entries, 387 repeated represented sequences. The resulting 136,201 targets provide a proxy for CD104. A peptide unique in this reference is not necessarily unique across all cultivars. Native outputs and per-run denominators are preserved for each search.
4. Conversion used ThermoRawFileParser 2.0.0-dev with vendor peak picking [5,6]. A warning concerned missing m/z data at B3_5 scan 18953. That run remained in the study. The denominator of 280,149 is the recorded MS2 count. Precursor isotope correction was allowed while high-resolution fragment deisotoping was disabled for ion-trap MS2.
5. The [smaller search](../configuracao/sage.json) allowed 7–50 residues, 500–6,000 Da and up to three variable modifications. Memory requirements motivated [expanded search](../configuracao/ampliado.json) limits of 7–30 residues, 500–4,000 Da, two variable modifications and fragment charge ≤2. The [matched pilot](../configuracao/restrito.json) on B1_3 yielded 1,251 accepted spectra with the smaller database and 7,795 with the expanded database at equal restrictions, out of 15,912. The original smaller pilot gave 1,757. The full comparisons change both search space and constraints. A single control pilot cannot estimate the effect across the whole study.
6. Each search included all runs jointly, generated decoys internally and retained one top target with ≥5 matching peaks and q ≤0.01 at all three levels. The [Sage configuration](https://sage-docs.vercel.app/docs/configuration) distinguishes peptide from protein N termini. The [protein-set calculation](https://github.com/lazear/sage/blob/v0.14.7/crates/sage/src/fdr.rs) allows overlapping accession combinations. This global threshold gives no separate 1% guarantee for bacteria, one-peptide accessions, protein groups constructed later or a post hoc intersection.

### Specificity and nitrogenase

Unmodified sequences were checked against all expanded targets after I/L collapse. Contaminants and plant–bacterial matches were separated. A single unique sequence sufficed for an accession. Total coverage is the fraction of representative residues covered by the union of mapped positions, including shared peptides. Unique-only coverage is provided separately. The 3,403 ambiguous plant groups have no independently supported member anywhere in the data. They cannot be added to the 502 individually supported plant accessions.

Two searches had to identify the same unique SmR1 sequence at the same scan in the same run. For NifH (D8IZK5), NifD (D8IZK4) and NifK (D8IZK3) we also required an isotope trace, a b and a y match and fragments accounting for at least 60% of inter-residue bonds within 0.5 Da. The [139 accepted scans](../resultados/validacao/intersecao_nif.tsv) are a subset of a union of 181 candidate spectra. This cross-check uses the original observations twice. The other [bacterial targets](../resultados/funcional/bacteria_duas_buscas.tsv) have the cross-search sequence and scan check only.

## Quantification and statistical analysis

Technical disagreement in some aligned measurements motivated exploratory local integration after inspection. No sample was discarded. The three group-level strategies share spectra and do not provide independent replication.

- **Local** anchored each form and charge to the first accepted MS2 in list order for that injection. Within ±35 s and ±5 ppm, the monoisotopic trace needed a point within 5 s, at least three points with adjacent gaps ≤6 s, at least two M+1 matches and isotope-profile cosine ≥0.7. Monoisotopic areas were integrated by trapezoids. These are physical checks without a separately estimated area FDR.
- **Direct** used Sage MS1 feature areas with 5 ppm tolerance, combined charge states, spectral angle 0.7 and feature q ≤0.01, requiring the peptidoform to also have an accepted MS2 identification in that injection.
- **Aligned** allowed cross-run aligned features at the same feature q threshold, including those lacking a same-injection MS2 match. No transfer established bacterial identification. The joint-signal technical correlations in the direct version ranged from 0.552 to 0.964, compared with 0.980 to 0.989 locally.

For each injection, subtract the median deviation from each peptidoform's across-run log₂ median, using plant forms present in ≥12 runs. The local analysis used 4,267 reference forms. Average available log₂ measurements within pool, retaining singletons. For display, use sequential medians over forms and sequences and back-transform. Treatment means are geometric. For modelling, retain forms present in ≥3 pools, centre each on its median and aggregate over forms within sequence and sequences within accession or group. Missing observations remain missing. The bacterial display uses the plant-derived offsets and is sensitive to the relative amount of bacterial material.

The [accession model](../scripts/apresentacao/modelo.R) uses unique sequences and ≥2 pools per treatment with measurable signal. The [group model](../scripts/comparar.R) additionally requires ≥2 distinct quantified sequences and removes sequences ambiguous across observed sets. Fit an unpaired model with three group means, robust empirical Bayes moderation, an F test on two independent contrasts and two-sided moderated t tests for A/B, C/A and C/B [9]. Apply Benjamini–Hochberg [10] across the 187 omnibus tests and separately across 561 pairwise tests. Each group analysis has its own adjustment across groups and contrasts. Ratios are 2 raised to the log₂ difference. Reported 95% intervals are pointwise model intervals, without adjustment for selection or multiplicity. At q <0.05 the 11 selected groups passed both C contrasts in all three methods with consistent direction. This intersection has no separately controlled FDR.

The [pool variability table](pool_variation.tsv) uses the sample SD divided by the arithmetic mean ×100 after back-transforming the 139 complete nonconstant relative profiles. Quantiles use linear interpolation. This descriptive, complete-case summary has no prespecified acceptance threshold. The scatterplot shows T0349 and T2399 selected post hoc. For each we back-transformed both limits from [local group tests](../resultados/ampliado/analise/local/comparacoes.tsv). All nine points per group are available in [the profile table](../resultados/funcional/perfil_c.tsv).

### Functional tests and sensitivity

GO annotations [11] include electronic evidence. GO Slim summaries used same-axis is_a and part_of relationships in the 2026-07-26 ontology. Species-specific KEGG mapping [12] preferred direct identifiers, followed by accession, GeneID and species-checked LOC matches. Shared groups required annotation agreement across candidates. Of 502 plant accessions, 468 had GO, 295 had KEGG Orthology and 243 had a pathway annotation. Counts for 285 SmR1 candidates were 251, 244 and 188. A missing link does not imply a missing pathway.

One-sided hypergeometric tests compared the higher or lower accessions in each contrast with the same 187 eligible plant accessions. Category size was 5–182. One adjustment covered 534 tests across categories, contrasts and directions. Six terms passed at q <0.05, several with overlapping membership. A separate sensitivity check compared the median log₂ difference across complete category members under all 20 three-versus-three label allocations. The two-sided p = 0.10 results address a different statistic. The two terms were selected after inspection.

For 776 common complete groups, [mean between-pool squared differences corrected for within-group dispersion](../resultados/ampliado/analise/concordancia.json) gave C–A and C–B values of 0.313 and 0.144 locally, 0.486 and 0.845 by direct integration, and 0.505 and 0.830 by aligned integration. The closest control changes. The sensitivity analyses include leave-one-pool-out effects, mean injection time as a linear covariate and removal of plastid-related annotations. These checks cannot resolve an abrupt between-batch difference. The lack of an inoculated N-supplied treatment precludes estimation of an interaction.

### Evidence files

[Sample identities](../metadata/runs.tsv) · [Filtered reference checks](../resultados/validacao/esperado.json) · [Accession effect sizes and intervals](../resultados/apresentacao/ampliado_unico_contrastes.tsv) · [Enrichment universe and test results](../resultados/funcional/enriquecimento.tsv) · [Category sensitivity](../resultados/funcional/sensibilidade.tsv) · [Verification instructions](../REPRODUCIBILITY.md)

The animated scenarios illustrate alternative explanations for the observations. They have no fitted probabilities, predicted fluxes or independent experimental status.
