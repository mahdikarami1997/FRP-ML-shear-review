# Shear capacity of FRP-reinforced concrete beams: controlled demonstration and reliability checks

Data and code for: M. Karamipour, Y. Sharifi. Machine-learning prediction of the shear capacity of FRP-reinforced concrete beams: a systematic review of evaluation practices and a controlled demonstration. Structures (submitted).

## Files

| File | Content |
|---|---|
| `data/beam_database_451.xlsx` | 451 FRP-reinforced concrete beams without stirrups from 67 source papers, compiled from Di et al. (2025), doi:10.1016/j.istruc.2025.109677, and Mukhtar and Deifalla (2023), doi:10.1016/j.jobe.2023.106633. Sheet References gives the original test report of every beam; sheet Notes gives the definitions and data checks. |
| `data/reliability_check.xlsx` | Reliability checks of the appraisal (Section 2.9 of the paper): the first author's blind re-rating of the critical items, the resulting decisions, and the consistency check by two AI models. See sheet notes. |
| `code/controlled_demonstration.py` | Trains XGBoost, a multilayer perceptron and support vector regression under five evaluation protocols (P0 to P4) and evaluates CSA S806-12 on the same test beams. |
| `code/summarise_demonstration.py` | Medians, interquartile ranges and paired comparisons over the 100 repetitions. |
| `results/controlled_demonstration_results.xlsx` | Results reported in Section 3.7 of the paper: summary, paired comparisons and every repetition. |

## Running the demonstration

Python 3.10. Install the packages with `pip install -r code/requirements.txt`, then, in the `code` folder:

```
python controlled_demonstration.py --reps 100
python summarise_demonstration.py
```

The random seeds are fixed, so the results in `results/` are reproduced. The first script saves each run in `code/parts/` and stops after `--budget` seconds (default 540); run it again until no tasks are left.

## Licence

Code: MIT (`LICENSE`). Data: CC BY 4.0 (`LICENSE-data`). When using the beam database, please also cite the two source databases and the original test reports listed in it.
