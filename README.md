# Data and code: ML prediction of the shear capacity of FRP-reinforced concrete beams — systematic review and controlled demonstration

Accompanies: M. Karamipour, Y. Sharifi. *Machine-learning prediction of the shear capacity of FRP-reinforced concrete beams: a systematic review of evaluation practices and a controlled demonstration*. Structures (submitted). DOI to be added.

## Contents
| Path | What it is |
|---|---|
| `data/FRP_ML_shear_review_ratings_73_studies.xlsx` | The 73 included studies: bibliographic data, extraction data, the 21 checklist ratings with the supporting quote or note and its location in each paper, the overall risk of optimistic accuracy, reporting completeness, and the 12 flags. See its README sheet. |
| `code/reproduce_review_counts.py` | Recomputes the overall risk (rule on items B2, D2, D4), reporting completeness and item counts from the ratings file. |
| `code/controlled_demo/` | Code and results of the controlled demonstration (XGBoost, five evaluation protocols, 100 repeated splits). |
| `data/FRP_shear_database_v1.0.xlsx` | PENDING — beam database of the demonstration (see `code/controlled_demo/README.md`). |

The checklist questions are given in Table 2 of the paper.

## Licenses
Code: MIT (`LICENSE`). Ratings and extraction data: CC BY 4.0 (`LICENSE-data`). Quotations from the reviewed papers are short excerpts reproduced for scholarly review; copyright remains with their authors and publishers.

## How to cite
See `CITATION.cff`.
