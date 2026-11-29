"""
Controlled demonstration for Paper A (ML review, FRP-RC shear).

Question: how much does the evaluation protocol alone change the accuracy that an
ML study would report, on the same data with the same algorithm?

Data   : frozen database v1.0 (451 FRP-RC beams without stirrups, 67 source papers)
         ../../../../09_NEW_FRP-Shear-Benchmark/Data/v1.0_FROZEN_2026-11-18/FRP_shear_database_clean.xlsx
Inputs : b, d, a/d, f'c, rho_f, E_f, FRP type (one-hot)   -> inputs commonly used in the reviewed studies
Target : V_exp (kN)
Model  : XGBoost (a tree ensemble; NOTE: ANN is the most frequent family in the review, 24 vs 15 tree ensembles), small fixed grid

Protocols (mapped to checklist items):
  P0 apparent  : tuned by 5-fold CV on all data, accuracy on the SAME (training) data      -> D2(a) "No"
  P1 leaky     : random 80/20 split over beams; config chosen by its TEST score            -> D2(b) "No"
  P2 random    : random 80/20 split over beams; config chosen by 5-fold CV in training    -> D2 "Yes", D7 "No"
  P3 replicate : as P2 but beams with identical inputs kept together (grouped split + CV) -> D2(h) respected
  P4 study     : whole source papers held out (~20% of beams); GroupKFold CV in training  -> D7 (source-independent)

Each protocol is repeated over the same seeds. Usage:
  python controlled_demo.py --reps 30            (writes results_per_rep.csv, appends if it exists)
  python controlled_demo.py --start 10 --reps 10 (resume)
"""
import argparse, itertools, json, os, time
import numpy as np, pandas as pd
from sklearn.model_selection import KFold, GroupKFold
from sklearn.metrics import r2_score, mean_squared_error
from xgboost import XGBRegressor

HERE = os.path.dirname(os.path.abspath(__file__))
DB = None  # set with --db (database available from the authors on request)
OUT = os.path.join(HERE, "results_per_rep.csv")

GRID = [dict(max_depth=md, learning_rate=lr, min_child_weight=mcw)
        for md, lr, mcw in itertools.product([3, 5], [0.05, 0.1], [1, 3])]   # 8 configs
FIXED = dict(n_estimators=300, subsample=0.8, colsample_bytree=0.9,
             tree_method="hist", n_jobs=4, verbosity=0)
TEST_FRAC = 0.2


def load():
    global DB
    d = pd.read_excel(DB, "Database")
    num = ["b (mm)", "d (mm)", "a/d", "f'c (MPa)", "ρf (%)", "Ef (GPa)"]
    X = pd.concat([d[num], pd.get_dummies(d["FRP type"], prefix="FRP", dtype=float)], axis=1)
    y = d["Vexp (kN)"].to_numpy(float)
    paper = d["Paper ID"].astype(str).to_numpy()
    rep_key = d[num + ["FRP type"]].astype(str).agg("|".join, axis=1)
    rep_group = pd.factorize(rep_key)[0]
    return X.to_numpy(float), y, paper, rep_group


def model(cfg, seed):
    return XGBRegressor(**FIXED, **cfg, random_state=seed)


def metrics(y, p):
    r = y / p
    return dict(R2=r2_score(y, p), RMSE=float(np.sqrt(mean_squared_error(y, p))),
                MAPE=float(np.mean(np.abs(y - p) / y) * 100),
                mean_ratio=float(r.mean()), cov_ratio=float(r.std(ddof=1) / r.mean() * 100))


def cv_select(X, y, groups, seed):
    """Choose config by 5-fold CV inside the training data (grouped if groups given)."""
    if groups is None:
        splits = list(KFold(5, shuffle=True, random_state=seed).split(X))
    else:
        # shuffle group order so GroupKFold differs between seeds
        rng = np.random.default_rng(seed)
        u = np.unique(groups); perm = dict(zip(u, rng.permutation(len(u))))
        splits = list(GroupKFold(5).split(X, y, np.array([perm[g] for g in groups])))
    best, best_rmse = None, np.inf
    for cfg in GRID:
        err = []
        for tr, va in splits:
            m = model(cfg, seed).fit(X[tr], y[tr])
            err.append(mean_squared_error(y[va], m.predict(X[va])))
        if np.mean(err) < best_rmse:
            best, best_rmse = cfg, np.mean(err)
    return best


def group_split(groups, seed, frac=TEST_FRAC):
    """Hold out whole groups until >= frac of the rows are in the test set."""
    rng = np.random.default_rng(seed)
    u = rng.permutation(np.unique(groups))
    test, n = [], 0
    for g in u:
        if n >= frac * len(groups):
            break
        test.append(g); n += np.sum(groups == g)
    te = np.isin(groups, test)
    return np.where(~te)[0], np.where(te)[0]


def random_split(n, seed, frac=TEST_FRAC):
    idx = np.random.default_rng(seed).permutation(n)
    k = int(round(frac * n))
    return idx[k:], idx[:k]


def run_rep(seed, X, y, paper, rep_group):
    rows = []
    # P1 and P2 share the same random split
    tr, te = random_split(len(y), seed)
    # P1 leaky: choose config on test score
    best, best_r2, best_pred = None, -np.inf, None
    for cfg in GRID:
        p = model(cfg, seed).fit(X[tr], y[tr]).predict(X[te])
        if r2_score(y[te], p) > best_r2:
            best, best_r2, best_pred = cfg, r2_score(y[te], p), p
    rows.append(dict(protocol="P1_leaky_tuned_on_test", seed=seed, n_test=len(te), **metrics(y[te], best_pred)))
    # P2 random, clean tuning
    cfg = cv_select(X[tr], y[tr], None, seed)
    p = model(cfg, seed).fit(X[tr], y[tr]).predict(X[te])
    rows.append(dict(protocol="P2_random_split", seed=seed, n_test=len(te), **metrics(y[te], p)))
    # P3 replicate-grouped
    tr, te = group_split(rep_group, seed)
    cfg = cv_select(X[tr], y[tr], rep_group[tr], seed)
    p = model(cfg, seed).fit(X[tr], y[tr]).predict(X[te])
    rows.append(dict(protocol="P3_replicate_grouped", seed=seed, n_test=len(te), **metrics(y[te], p)))
    # P4 study-grouped
    tr, te = group_split(paper, seed)
    cfg = cv_select(X[tr], y[tr], paper[tr], seed)
    p = model(cfg, seed).fit(X[tr], y[tr]).predict(X[te])
    rows.append(dict(protocol="P4_study_grouped", seed=seed, n_test=len(te),
                     n_test_papers=len(np.unique(paper[te])), **metrics(y[te], p)))
    return rows


def apparent(X, y, seed=0):
    cfg = cv_select(X, y, None, seed)
    p = model(cfg, seed).fit(X, y).predict(X)
    return dict(protocol="P0_apparent_all_data", seed=seed, n_test=len(y), **metrics(y, p))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--reps", type=int, default=30)
    ap.add_argument("--db", required=True, help="path to FRP_shear_database_clean.xlsx (sheet 'Database')")
    a = ap.parse_args()
    DB = a.db
    X, y, paper, rep_group = load()
    done = pd.read_csv(OUT) if os.path.exists(OUT) else pd.DataFrame()
    rows = []
    if done.empty or "P0_apparent_all_data" not in set(done.get("protocol", [])):
        rows.append(apparent(X, y))
    for s in range(a.start, a.start + a.reps):
        if not done.empty and s in set(done.loc[done.protocol != "P0_apparent_all_data", "seed"]):
            continue
        t = time.time()
        rows += run_rep(s, X, y, paper, rep_group)
        pd.concat([done, pd.DataFrame(rows)]).to_csv(OUT, index=False)
        print(f"seed {s} done in {time.time()-t:.1f}s", flush=True)
    print("saved", OUT)
