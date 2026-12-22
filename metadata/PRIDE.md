# ProteomeXchange / PRIDE preparation

**Status** · Locally staged for investigator review. No submission, accession or reviewer credentials have been assigned by PRIDE.

The [PRIDE format guide](https://github.com/PRIDE-Archive/pride-resources/blob/main/guidelines/pride-submission-formats-guidelines.md), [EBI submission overview](https://www.ebi.ac.uk/training/online/courses/pride-quick-tour/submitting-data-to-pride/) and [SDRF specification](https://sdrf.quantms.org/specification.html) inform the package. It uses original RAW, open mzML, native Sage results, ordinary TSV, JSON, FASTA and SDRF. No output has been relabelled as mzIdentML or mzTab.

## Proposed metadata

**Title** · Shotgun proteomics of wheat cv. CD104 roots under nitrogen omission with and without Herbaspirillum seropedicae SmR1

**Description** · Reanalysis of the same 18 label-free DDA runs as the [2021 UFPR dissertation](https://acervodigital.ufpr.br/handle/1884/76553). Nine independent six-plant root pools were collected after 21 days in sucrose-free MS medium. Treatments were nitrogen supplied, nitrogen omitted, and nitrogen omitted with SmR1. Each pool had two technical injections. No isotope-based nitrogen-transfer measurement was made.

**Material** · Triticum aestivum (NCBI 4565), CD104 roots, with Herbaspirillum seropedicae SmR1 (NCBI 757424) in the inoculated treatment. The host cultivar differs from the expanded reference.

**Protocols** · [S1](../manuscript/S1-methods.md) documents extraction, in-gel trypsin digestion, nanoLC, LTQ Orbitrap XL CID acquisition and data analysis. Small and expanded libraries were searched separately against the same files with different peptide restrictions. Both searches used carbamidomethyl-C, oxidation-M and protein N-terminal acetylation. Keep the two searches separate.

## Staging

After a full restore, run `python3 -B tools/prepare_pride.py PRIDE`. The tool copies and verifies 50 files and creates [an inventory](pride-inventory.tsv). Local folder names are organisational labels. Use the submission interface to assign supported file categories.

- 18 original RAW and 18 corresponding mzML matched by stem.
- Two native Sage result tables, two LFQ tables and two effective configurations. Each full search covers all 18 runs. Prefixes identify the search.
- Two input configurations and two FASTA libraries. Decoys were generated internally.
- Three accession-level tables for identification, modelling and contrasts, plus [the SDRF](CD104.sdrf.tsv).

The table passed structural validation with sdrf-pipelines 2.0.0 using `parse_sdrf validate-sdrf --skip-ontology -s metadata/CD104.sdrf.tsv`. Versions are SDRF 2.0.0, plants 1.1.0 and MS proteomics 2.0.0. Live ontology validation and curator acceptance remain pending. Treatment is investigator-reported. The SDRF describes the reanalysis.

## Before deposit

Check for an earlier ProteomeXchange record of these acquisitions with the original team and confirm the original or reanalysis route with PRIDE. Confirm the depositor, principal investigator, institutional contacts, release terms and contributor information. Use an authorised account, check current output support, run the service validator and add an accession only after actual assignment. The technical repository owner is not designated as the scientific contact.
