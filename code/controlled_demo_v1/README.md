# Controlled demonstration: effect of the evaluation protocol on reported ML accuracy (FRP-RC beam shear)

Code accompanying the paper (title, authors and DOI to be added after publication).

The same XGBoost model is trained on the same experimental database of 451 FRP-RC beams without stirrups under five evaluation protocols:
P0 training and evaluation on all data; P1 random 80/20 split with settings chosen on the test set; P2 random split with settings chosen by 5-fold CV in training;
P3 as P2 with identical-input beams kept together; P4 whole source papers held out (about 20% of beams), grouped CV for tuning.
P1-P4 are repeated with 100 random splits (seeds 0-99).

## Files
- `controlled_demo.py` runs the protocols and writes `results_per_rep.csv` (included: results of the paper).
- `summarise_demo.py` writes `T_controlled_demo.csv`, `paired_differences.json`, `Fig_controlled_demo.png` and `Fig_controlled_demo_data.xlsx` (data to redraw the figure).
- `figdata.py` helper for the figure data file.

## Data
The beam database is `../../data/FRP_shear_database_v1.0.xlsx` (451 FRP-RC beams without stirrups, 67 source papers; sources in its References sheet).

## Run
```
pip install -r requirements.txt
python controlled_demo.py --db ../../data/FRP_shear_database_v1.0.xlsx --start 0 --reps 100
python summarise_demo.py
```
Environment used for the paper: Python 3.10, xgboost 3.2.0, scikit-learn 1.7.2.
