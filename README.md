> **Version 1.2 (revision R1):** 75 studies; main analysis without the replicate rule (h); reliability check (folder reliability_check); controlled demonstration v2 (code/controlled_demo_v2). Version 1.0/1.1 files of the demonstration are kept in code/controlled_demo_v1.

# Data and code: ML prediction of the shear capacity of FRP-reinforced concrete beams — systematic review and controlled demonstration

Accompanies: M. Karamipour, Y. Sharifi. *Machine-learning prediction of the shear capacity of FRP-reinforced concrete beams: a systematic review of evaluation practices and a controlled demonstration*. Structures (submitted). DOI to be added.

## Contents
| Path | What it is |
|---|---|
| `data/FRP_ML_shear_review_ratings_75_studies.xlsx` | The 75 included studies: bibliographic data, extraction data, the 21 checklist ratings with the supporting quote or note and its location in each paper, the overall risk of optimistic accuracy, reporting completeness, and the 13 flags. See its README sheet. |
| `code/reproduce_review_counts.py` | Recomputes the overall risk (rule on items B2, D2, D4), reporting completeness and item counts from the ratings file. |
| `code/controlled_demo_v2/` | Code and results of the controlled demonstration used in revision R1 (XGBoost, ANN and SVR; all 451 beams and the slender subset; CSA S806-12 baseline on the same test beams). |
| `code/controlled_demo_v1/` | Code and results of the demonstration in versions 1.0/1.1 (XGBoost, five evaluation protocols, 100 repeated splits), kept for traceability. |
| `reliability_check/` | Data of the reliability checks: first-author verification of the critical and main reporting items, and the AI consistency check (two AI models, pseudonymised exports and agreement code). See its README. |
| `data/FRP_shear_database_v1.0.xlsx` | Beam database of the controlled demonstration: 451 FRP-RC beams without stirrups from 67 source papers, merged from Di et al. (2025, Structures 80:109677, doi:10.1016/j.istruc.2025.109677) and Mukhtar & Deifalla (2023, J. Build. Eng. 72:106633, doi:10.1016/j.jobe.2023.106633), with duplicates and out-of-scope tests removed and part of the values checked against the original test reports (see sheet Notes). Sheet References lists the original test report of every beam; please cite them and the two source databases when using the data. |

The checklist questions are given in Table 1 of the paper; the decision rules are given in Table S3 of its supplementary material.

## Licenses
Code: MIT (`LICENSE`). Ratings and extraction data: CC BY 4.0 (`LICENSE-data`). Quotations from the reviewed papers are short excerpts reproduced for scholarly review; copyright remains with their authors and publishers.

## How to cite
See `CITATION.cff`.
