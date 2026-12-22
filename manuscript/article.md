# Nitrogenase peptides and carbon metabolism in wheat roots inoculated with *Herbaspirillum seropedicae*

A proteomic reanalysis of *Triticum aestivum* cv. CD104

Study conception and scientific leadership by **Marise Fonseca dos Santos**, Universidade Federal do Paraná (UFPR), Brazil. Research manuscript for investigator review.

## Abstract

Do wheat roots exposed to *Herbaspirillum seropedicae* SmR1 under nitrogen omission resemble roots supplied with nitrogen? We reanalysed 18 label-free mass spectrometry runs from nine independent root pools of wheat cultivar CD104. Each treatment comprised three pools. Uninoculated plants grew with or without supplied nitrogen, and inoculated plants grew without supplied nitrogen. Two searches of the same spectra agreed on 22 distinct peptides from the bacterial nitrogenase components NifH, NifD and NifK. All three components were detected in every inoculated pool and none passed the same checks in either control. Among 187 plant accessions eligible for quantitative testing, 77 differed between inoculated and uninoculated roots under nitrogen omission at a false discovery rate threshold of 5%. A separate analysis of protein groups placed pyruvate kinase and aspartate aminotransferase above both controls across three quantification strategies. The inoculated samples therefore showed a distinct protein profile. Acquisition order remains a competing explanation for quantitative differences. Neither nitrogenase activity nor transfer of atmospheric nitrogen to wheat was measured.

## Background and objective

The original dissertation described changes in root glycolysis and amino acid metabolism in this experiment [1]. An independent study of *H. seropedicae* colonising wheat roots found transcriptional responses associated with low oxygen and nitrogen fixation [2]. Those responses make the origin and destination of nitrogen important, yet protein detection alone cannot resolve either question [3].

We revisited the original spectra to ask which bacterial assignments survive an expanded wheat sequence search and which host differences recur against both controls. The reanalysis adds scan-level evidence, explicit treatment of shared peptides and a comparison of three ways to quantify the same acquisitions.

**Keywords** · wheat roots, diazotroph, nitrogen omission, label-free proteomics, protein inference

<!-- page -->

## Materials and methods

### Experimental unit and acquisition

In the experiment reported by Gonzalez [1], wheat grew in sucrose-free Murashige and Skoog medium for 21 days. Each biological replicate combined roots collected together from six plants to obtain approximately 0.5 g for extraction. Pooling preceded sample preparation. The three independent pools per condition were unpaired. Each digest was injected twice. The experimental unit was the pool (n = 3 per treatment).

| Treatment | Medium nitrogen | Inoculation | Root pools |
| --- | --- | --- | --- |
| B · CN_B | Supplied | None | B1, B3, B4 |
| A · SN_A | Omitted | None | A1, A3, A4 |
| C · SNI_C | Omitted | SmR1 | C1, C2, C4 |

The original extraction [1, 4] omitted polyvinylpolypyrrolidone and included trichloroacetic acid precipitation in acetone. Following a short SDS-PAGE run, proteins underwent in-gel reduction, alkylation and trypsin digestion. C18-cleaned peptides were analysed by nanoLC on an LTQ Orbitrap XL [1]. All RAW methods recorded an MS1 range of m/z 300–1,800, followed by up to ten ion-trap CID spectra per cycle. [Supplementary Methods S1](https://github.com/angusbreno/cd104-root-proteomics/blob/main/manuscript/S1-methods.md) documents the difference from the reported upper limit and all search changes.

### Identification and relative abundance

ThermoRawFileParser converted RAW to mzML [5, 6]. Sage [7] searched a deduplicated reviewed Triticeae database with SmR1 and contaminants, then an expanded database including the Chinese Spring wheat proteome [8]. The latter supplied the main quantitative results. Both searches used Trypsin/P with precursor and fragment tolerances of ±10 ppm and ±0.5 Da, respectively. Cysteine carbamidomethylation was fixed. Methionine oxidation and protein N-terminal acetylation were variable. We required target matches with q ≤ 0.01 at spectrum, peptide and protein-set levels. For individual accessions we required at least one peptide unique after merging leucine and isoleucine for sequence matching.

After inspecting technical repeatability, we integrated MS1 peaks around each fragmentation event, normalised against plant peptides and averaged technical measurements on the log₂ scale. No missing value was imputed. Robust empirical Bayes models in limma tested three contrasts [9]. Benjamini–Hochberg adjustment covered all 561 accession contrasts together [10]. We adjusted the 187 omnibus tests and 534 directional overrepresentation tests separately. Gene Ontology (GO) and KEGG supplied functional annotations [11, 12].

<!-- page -->

## Results

### Nitrogenase peptides occurred across the inoculated pools

Of 280,149 recorded MS2 spectra, 33,323 (11.9%) passed all three filters with the smaller plant reference and 131,476 (46.9%) with the expanded reference. The searches also differed in peptide constraints. This comparison measures the combined effect of those choices. The expanded search assigned 5,686 candidate bacterial spectra in C, six in A and eight in B. Those control matches motivated a stricter check of nitrogenase.

The two searches agreed on scan and sequence for 55 NifH, 33 NifD and 51 NifK spectra, representing six, six and ten distinct sequences, respectively. All passed additional isotope and fragment checks (Fig. 1). No control scan met those criteria for these three proteins.

![Nitrogenase peptide spectra by injection](figure-1.png)

*Figure 1. Accepted spectra by injection, in chronological order. Labels #1 and #2 denote technical injections within a pool. A zero means that no spectrum passed this rule. Counts describe evidence for identity and are not abundance estimates.*

### Host coverage and variability

At least one unique sequence supported 502 plant and 285 candidate bacterial accessions. Of the plant accessions, 404 appeared in at least two pools of one or more treatments and 188 met that criterion in all three treatments. Separately, 3,403 plant groups had no member individually supported by a unique peptide anywhere in the experiment.

Across the 139 plant profiles complete in all nine pools, median within-treatment coefficients of variation were 12.1% in B, 12.6% in A and 14.5% in C. Their interquartile ranges were 7.3–17.4%, 7.4–21.5% and 9.5–20.8%, respectively. Technical injection pairs had Pearson correlations of 0.980–0.989 for jointly measured plant peptidoforms. These summaries describe different sources of variation.

<!-- page -->

### Plant proteins differed across the three treatments

Of 187 eligible plant accessions, 95 passed the adjusted global test at q < 0.05. Relative to both controls, 19 accessions were higher and six lower in C at the same pairwise threshold. The intersection is descriptive. A and B differ in nitrogen supply, whereas C and A differ in inoculation under nitrogen omission. The third contrast changes both factors.

| Contrast | Higher | Lower | Total at q < 0.05 |
| --- | --- | --- | --- |
| A versus B | 37 | 32 | 69 |
| C versus A | 46 | 31 | 77 |
| C versus B | 35 | 21 | 56 |

*Table 1. Direction refers to the first treatment. Each row covers the same 187 accessions. Counts can overlap across rows. The supplement provides effect estimates and uncertainty.*

In C versus A, 12 of 19 carbohydrate-metabolism accessions were higher, compared with 34 of the remaining 168 (GO:0005975, adjusted q = 0.0358). In A versus B, 10 of 18 oxidative-stress accessions were higher, compared with 27 of 169 others (GO:0006979, q = 0.0358). For both categories, a separate sample-label permutation check on complete profiles gave a descriptive two-sided p = 0.10.

### Two enzyme groups separated C from both controls

Among 899 plant groups testable with three quantification methods, five were higher and six lower in C than in both controls across all methods. Nine showed complete separation of C from A and B. Local C/A ratios were 2.00 (95% CI 1.71–2.35) for pyruvate kinase and 1.77 (1.48–2.12) for aspartate aminotransferase (Fig. 2).

![Individual root pool measurements for two enzyme groups](figure-2.png)

*Figure 2. Each point represents one biological pool. Local MS1 signals are expressed relative to the centred peptide profiles. Both groups contain shared sequences. The data do not identify a particular isoform.*

<!-- page -->

## Discussion

### A distinct root response under nitrogen omission

The comparison of C with both controls extends the glycolytic and amino acid patterns discussed by Gonzalez [1]. For pyruvate kinase, estimated C/A abundance ratios ranged from 2.00 to 2.10 across methods and C/B ratios from 1.72 to 1.98. For aspartate aminotransferase the corresponding ranges were 1.77–2.00 and 2.10–2.65. In 27 groups C was closer to B than A was across methods. Across 776 complete groups, however, the nearest control to C depended on quantification. A global return to the nitrogen-supplied state is unsupported.

Pyruvate kinase converts phosphoenolpyruvate and ADP into pyruvate and ATP. Aspartate aminotransferase reversibly transfers an amino group between glutamate and oxaloacetate, linking amino acid metabolism to carbon skeletons [13, 14]. Their joint abundance pattern raises a question about how roots distribute carbon and amino groups. Establishing flux would require independent metabolic measurements. The higher oxidative-stress protein abundance in A relative to B also cautions against treating every root response as specific to inoculation.

### Alternative destinations for nitrogen and carbon

The detection of NifH, NifD and NifK establishes that components of the bacterial nitrogenase machinery were present in the root preparation. Detection of bacterial GlnA, GlnK and AmtB also supports a possible role for bacterial ammonium assimilation and regulation [15]. Fixed nitrogen could remain in bacterial biomass. The data cannot place bacteria within root tissue or distinguish nitrogen retained by bacteria from nitrogen acquired by the plant [3].

Changes in oxygen availability offer another explanation. Wheat fermentation enzymes respond to oxygen limitation [16]. Here, pyruvate decarboxylase and alcohol dehydrogenase groups differed more consistently between C and B than between C and A. SmR1 proteins associated with polyhydroxybutyrate metabolism are compatible with bacterial carbon storage [2, 17]. Oxygen, ethanol and polymer content were not measured in these samples.

### Limits and conclusion

The six C injections preceded all controls. Removing one pool at a time or fitting a linear time trend preserved the direction of the 11 selected groups. An abrupt instrumental shift remains inseparable from treatment. Light exposure of roots may also influence plastid proteins. No inoculated, nitrogen-supplied arm was available. The most defensible conclusion is co-detection of nitrogenase components and a distinct host protein profile. An independent study with interleaved acquisitions and isotope evidence in plant tissue separated from bacterial biomass would test the proposed link [3].

<!-- page -->

## Data availability and reproducibility

The [public CD104 repository](https://github.com/angusbreno/cd104-root-proteomics) provides the sample map in SDRF-Proteomics format [18], analysis code, tables and an interactive atlas. Release v1.0.0 contains the 18 RAW files with mzML counterparts, both search databases, native search results and a stand-alone verification archive. Supplementary Methods S1 identifies archived settings, changes from the original analysis and exploratory decisions. No ProteomeXchange accession has been assigned to this release.

## Contributions and review status

Marise Fonseca dos Santos conceived and led the study and supervised the original dissertation. Alessandro Augusto Gonzalez authored the dissertation describing the experiment [1]. Breno Santos coordinated technical publication on GitHub. OpenAI Codex assisted with scripting, checks and manuscript drafting. The research team must confirm the author list, contributions, disclosures and final text before journal submission. This working manuscript has not undergone peer review.

## References

1. Gonzalez AA. Análise proteômica diferencial da raiz do trigo (Triticum aestivum var. Lini) cv. CD104 na ausência de nitrogênio e na presença da bactéria Herbaspirillum seropedicae SmR1. MSc dissertation, Universidade Federal do Paraná, Palotina (2021). [UFPR record](https://acervodigital.ufpr.br/handle/1884/76553)

2. Pankievicz VCS et al. RNA-seq transcriptional profiling of Herbaspirillum seropedicae colonizing wheat (Triticum aestivum) roots. Plant Mol Biol 90, 589–603 (2016). [doi:10.1007/s11103-016-0430-6](https://doi.org/10.1007/s11103-016-0430-6)

3. Ladha JK et al. Biological nitrogen fixation and prospects for ecological intensification in cereal-based cropping systems. Field Crops Res 283, 108541 (2022). [doi:10.1016/j.fcr.2022.108541](https://doi.org/10.1016/j.fcr.2022.108541)

4. Vasconcelos EAR et al. Protein extraction from cowpea tissues for 2-D gel electrophoresis and MS analysis. Chromatographia 62, 447–450 (2005). [doi:10.1365/s10337-005-0637-1](https://doi.org/10.1365/s10337-005-0637-1)

5. Hulstaert N et al. ThermoRawFileParser: modular, scalable, and cross-platform RAW file conversion. J Proteome Res 19, 537–542 (2020). [doi:10.1021/acs.jproteome.9b00328](https://doi.org/10.1021/acs.jproteome.9b00328)

6. Martens L et al. mzML—a community standard for mass spectrometry data. Mol Cell Proteomics 10, R110.000133 (2011). [doi:10.1074/mcp.R110.000133](https://doi.org/10.1074/mcp.R110.000133)

7. Lazear MR. Sage: an open-source tool for fast proteomics searching and quantification at scale. J Proteome Res 22, 3652–3659 (2023). [doi:10.1021/acs.jproteome.3c00486](https://doi.org/10.1021/acs.jproteome.3c00486)

<!-- page -->

## References continued

8. The UniProt Consortium. UniProt: the Universal Protein Knowledgebase in 2025. Nucleic Acids Res 53, D609–D617 (2025). [doi:10.1093/nar/gkae1010](https://doi.org/10.1093/nar/gkae1010)

9. Ritchie ME et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res 43, e47 (2015). [doi:10.1093/nar/gkv007](https://doi.org/10.1093/nar/gkv007)

10. Benjamini Y, Hochberg Y. Controlling the false discovery rate: a practical and powerful approach to multiple testing. J R Stat Soc B 57, 289–300 (1995). [doi:10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)

11. The Gene Ontology Consortium. The Gene Ontology knowledgebase in 2023. Genetics 224, iyad031 (2023). [doi:10.1093/genetics/iyad031](https://doi.org/10.1093/genetics/iyad031)

12. Kanehisa M et al. KEGG for taxonomy-based analysis of pathways and genomes. Nucleic Acids Res 51, D587–D592 (2023). [doi:10.1093/nar/gkac963](https://doi.org/10.1093/nar/gkac963)

13. Wulfert S et al. Transcriptional and biochemical characterization of cytosolic pyruvate kinases in Arabidopsis thaliana. Plants 9, 353 (2020). [doi:10.3390/plants9030353](https://doi.org/10.3390/plants9030353)

14. de la Torre F et al. Plastidic aspartate aminotransferases and the biosynthesis of essential amino acids in plants. J Exp Bot 65, 5527–5534 (2014). [doi:10.1093/jxb/eru240](https://doi.org/10.1093/jxb/eru240)

15. Noindorf L et al. Role of PII proteins in nitrogen fixation control of Herbaspirillum seropedicae strain SmR1. BMC Microbiol 11, 8 (2011). [doi:10.1186/1471-2180-11-8](https://doi.org/10.1186/1471-2180-11-8)

16. Waters I et al. Effects of anoxia on wheat seedlings. J Exp Bot 42, 1437–1447 (1991). [doi:10.1093/jxb/42.11.1437](https://doi.org/10.1093/jxb/42.11.1437)

17. Tirapelle EF et al. Identification of proteins associated with polyhydroxybutyrate granules from Herbaspirillum seropedicae SmR1—old partners, new players. PLoS ONE 8, e75066 (2013). [doi:10.1371/journal.pone.0075066](https://doi.org/10.1371/journal.pone.0075066)

18. Dai C et al. A proteomics sample metadata representation for multiomics integration and big data analysis. Nat Commun 12, 5854 (2021). [doi:10.1038/s41467-021-26111-3](https://doi.org/10.1038/s41467-021-26111-3)
