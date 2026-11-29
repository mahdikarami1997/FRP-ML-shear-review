"""
Controlled demonstration v2 (Paper A, revision R1; reviewer comments 3 and 4).

Changes from v1 (18 Nov 2026):
  * target: ln(V) for every ML model, back-transformed (v1: V for XGBoost)
  * three model families: XGBoost (tree ensemble), MLP (ANN), SVR with RBF kernel (kernel method)
  * random hyperparameter search with N_CFG configurations per model in every run (v1: 8-point grid)
  * two databases: all 451 beams, and the slender subset (a/d >= 2.5, 354 beams)
  * design-code baseline: CSA S806-12 (phi_c = 1, lambda = 1) evaluated on exactly the same test beams
Protocols (unchanged):
  P0 apparent  : tuned by 5-fold CV on all data, accuracy on the same data            -> D2(a) No
  P1 leaky     : random 80/20 split; configuration chosen by its TEST score             -> D2(b) No
  P2 random    : same split; configuration chosen by 5-fold CV inside the training set  -> D2 Yes, D7 No
  P3 replicate : as P2 but beams with identical inputs kept together                    -> D2(h) respected
  P4 study     : whole source papers held out (~20% of beams); GroupKFold CV by paper   -> D7 source-independent
Usage:
  python controlled_demo_v2.py --reps 100 --budget 540     (resumable; one CSV per (dataset, seed) task in parts/)
  python controlled_demo_v2.py --summarise
"""
import argparse, os, time, json, warnings
import numpy as np, pandas as pd
from multiprocessing import Pool
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(HERE, "..", "..", "..", "..", "09_NEW_FRP-Shear-Benchmark", "Data",
                  "v1.0_FROZEN_2026-11-18", "FRP_shear_database_clean.xlsx")
PARTS = os.path.join(HERE, "parts")
N_CFG = 60
TEST_FRAC = 0.2
NUM = ["b (mm)", "d (mm)", "a/d", "f'c (MPa)", "ρf (%)", "Ef (GPa)"]


def load(subset):
    d = pd.read_excel(DB, "Database")
    if subset == "slender":
        d = d[d["a/d"] >= 2.5].reset_index(drop=True)
    X = pd.concat([d[NUM], pd.get_dummies(d["FRP type"], prefix="FRP", dtype=float)], axis=1)
    y = d["Vexp (kN)"].to_numpy(float)
    paper = d["Paper ID"].astype(str).to_numpy()
    rep_group = pd.factorize(d[NUM + ["FRP type"]].astype(str).agg("|".join, axis=1))[0]
    return X.to_numpy(float), y, paper, rep_group, csa_s806_12(d)


def csa_s806_12(d):
    """CSA S806-12, cl. 8.4.4.5, members without shear reinforcement; nominal (phi_c = 1, lambda = 1).
    Vc = 0.05 km kr ks ka f'c^(1/3) bw dv, 0.11 sqrt(f'c) bw dv <= Vc <= 0.22 sqrt(f'c) bw dv, f'c <= 60 MPa,
    km = sqrt(Vf d / Mf) <= 1 with Mf/(Vf d) = a/d, kr = 1 + (Ef rho_f)^(1/3), ka = 2.5/(a/d) in [1, 2.5] for a/d < 2.5,
    ks = 750/(450 + d) <= 1 for d > 300 mm, dv = 0.9 d (total height not in the database)."""
    b, dd, ad = d["b (mm)"].to_numpy(float), d["d (mm)"].to_numpy(float), d["a/d"].to_numpy(float)
    fc = np.minimum(d["f'c (MPa)"].to_numpy(float), 60.0)
    rho = d["ρf (%)"].to_numpy(float) / 100.0; Ef = d["Ef (GPa)"].to_numpy(float) * 1000.0
    dv = 0.9 * dd
    km = np.minimum(1.0, np.sqrt(1.0 / ad))
    kr = 1.0 + np.cbrt(Ef * rho)
    ka = np.where(ad < 2.5, np.clip(2.5 / ad, 1.0, 2.5), 1.0)
    ks = np.where(dd > 300, np.minimum(1.0, 750.0 / (450.0 + dd)), 1.0)
    vc = 0.05 * km * kr * ks * ka * np.cbrt(fc) * b * dv
    vc = np.clip(vc, 0.11 * np.sqrt(fc) * b * dv, 0.22 * np.sqrt(fc) * b * dv)
    return vc / 1000.0


# ---------------- models and random search spaces ----------------
def sample_configs(family, seed, n=N_CFG):
    r = np.random.default_rng(10_000 + seed)
    lu = lambda lo, hi: float(np.exp(r.uniform(np.log(lo), np.log(hi))))
    out = []
    for _ in range(n):
        if family == "XGB":
            out.append(dict(max_depth=int(r.integers(2, 9)), learning_rate=lu(0.01, 0.3), n_estimators=int(r.integers(100, 801)),
                            min_child_weight=int(r.integers(1, 11)), subsample=float(r.uniform(0.6, 1.0)),
                            colsample_bytree=float(r.uniform(0.6, 1.0)), reg_lambda=lu(0.1, 10.0)))
        elif family == "MLP":
            hl = [(8,), (16,), (32,), (64,), (16, 8), (32, 16), (64, 32)][int(r.integers(0, 7))]
            out.append(dict(hidden_layer_sizes=hl, alpha=lu(1e-5, 1e-1), learning_rate_init=lu(1e-3, 3e-2),
                            activation=["relu", "tanh"][int(r.integers(0, 2))]))
        elif family == "SVR":
            out.append(dict(C=lu(0.1, 1000.0), gamma=lu(1e-3, 1.0), epsilon=lu(1e-3, 0.3)))
    return out


def make(family, cfg, seed):
    # all ML models are trained on ln(V) and back-transformed (positive predictions; same target for every family)
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler, FunctionTransformer
    from sklearn.compose import TransformedTargetRegressor
    if family == "XGB":
        from xgboost import XGBRegressor
        return TransformedTargetRegressor(regressor=XGBRegressor(**cfg, tree_method="hist", n_jobs=1, verbosity=0, random_state=seed),
                                          func=np.log, inverse_func=np.exp)
    if family == "MLP":
        from sklearn.neural_network import MLPRegressor
        reg = MLPRegressor(**cfg, max_iter=2000, random_state=seed)
    else:
        from sklearn.svm import SVR
        reg = SVR(kernel="rbf", **cfg)
    return TransformedTargetRegressor(regressor=make_pipeline(StandardScaler(), reg),
                                      transformer=make_pipeline(FunctionTransformer(np.log, np.exp, check_inverse=False), StandardScaler()))


def metrics(y, p):
    from sklearn.metrics import r2_score, mean_squared_error
    p = np.maximum(p, 1e-6); r = y / p
    return dict(R2=float(r2_score(y, p)), RMSE=float(np.sqrt(mean_squared_error(y, p))),
                MAPE=float(np.mean(np.abs(y - p) / y) * 100), mean_ratio=float(r.mean()),
                cov_ratio=float(r.std(ddof=1) / r.mean() * 100))


def folds(X, y, groups, seed):
    from sklearn.model_selection import KFold, GroupKFold
    if groups is None:
        return list(KFold(5, shuffle=True, random_state=seed).split(X))
    rng = np.random.default_rng(seed); u = np.unique(groups); perm = dict(zip(u, rng.permutation(len(u))))
    return list(GroupKFold(5).split(X, y, np.array([perm[g] for g in groups])))


def cv_select(family, cfgs, X, y, groups, seed):
    from sklearn.metrics import mean_squared_error
    sp = folds(X, y, groups, seed); best, best_e = None, np.inf
    for i, c in enumerate(cfgs):
        e = np.mean([mean_squared_error(y[va], make(family, c, seed).fit(X[tr], y[tr]).predict(X[va])) for tr, va in sp])
        if e < best_e: best, best_e = i, e
    return best


def group_split(groups, seed, frac=TEST_FRAC):
    rng = np.random.default_rng(seed); u = rng.permutation(np.unique(groups)); test, n = [], 0
    for g in u:
        if n >= frac * len(groups): break
        test.append(g); n += np.sum(groups == g)
    te = np.isin(groups, test); return np.where(~te)[0], np.where(te)[0]


def random_split(n, seed, frac=TEST_FRAC):
    idx = np.random.default_rng(seed).permutation(n); k = int(round(frac * n)); return idx[k:], idx[:k]


def run_task(task):
    subset, seed = task
    out = os.path.join(PARTS, f"{subset}_seed{seed:03d}.csv")
    if os.path.exists(out): return out
    X, y, paper, rep, vcode = load(subset); rows = []
    base = dict(subset=subset, seed=seed)
    trR, teR = random_split(len(y), seed)
    trG, teG = group_split(rep, seed)
    trP, teP = group_split(paper, seed)
    # design-code baseline on the same test beams (no training)
    for prot, te in [("P2_random_split", teR), ("P3_replicate_grouped", teG), ("P4_study_grouped", teP)]:
        rows.append(dict(base, model="CSA_S806_12", protocol=prot, n_test=len(te), cfg="", **metrics(y[te], vcode[te])))
    for fam in ["XGB", "MLP", "SVR"]:
        cfgs = sample_configs(fam, seed)
        # P1: configuration chosen by test score
        best, best_r2, best_p = None, -np.inf, None
        for i, c in enumerate(cfgs):
            p = make(fam, c, seed).fit(X[trR], y[trR]).predict(X[teR]); m = metrics(y[teR], p)
            if m["R2"] > best_r2: best, best_r2, best_p = i, m["R2"], p
        rows.append(dict(base, model=fam, protocol="P1_leaky_tuned_on_test", n_test=len(teR), cfg=json.dumps(cfgs[best]), **metrics(y[teR], best_p)))
        for prot, tr, te, g in [("P2_random_split", trR, teR, None), ("P3_replicate_grouped", trG, teG, rep[trG]),
                                ("P4_study_grouped", trP, teP, paper[trP])]:
            i = cv_select(fam, cfgs, X[tr], y[tr], g, seed)
            p = make(fam, cfgs[i], seed).fit(X[tr], y[tr]).predict(X[te])
            rows.append(dict(base, model=fam, protocol=prot, n_test=len(te), cfg=json.dumps(cfgs[i]),
                             n_test_papers=len(np.unique(paper[te])), **metrics(y[te], p)))
    pd.DataFrame(rows).to_csv(out, index=False); return out


def apparent_task(task):
    subset, fam = task
    out = os.path.join(PARTS, f"P0_{subset}_{fam}.csv")
    if os.path.exists(out): return out
    X, y, paper, rep, vcode = load(subset)
    if fam == "CSA_S806_12":
        r = [dict(subset=subset, seed=0, model=fam, protocol="P0_apparent_all_data", n_test=len(y), cfg="", **metrics(y, vcode))]
    else:
        cfgs = sample_configs(fam, 0); i = cv_select(fam, cfgs, X, y, None, 0)
        p = make(fam, cfgs[i], 0).fit(X, y).predict(X)
        r = [dict(subset=subset, seed=0, model=fam, protocol="P0_apparent_all_data", n_test=len(y), cfg=json.dumps(cfgs[i]), **metrics(y, p))]
    pd.DataFrame(r).to_csv(out, index=False); return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--reps", type=int, default=100); ap.add_argument("--budget", type=float, default=540)
    ap.add_argument("--procs", type=int, default=4); ap.add_argument("--summarise", action="store_true")
    a = ap.parse_args(); os.makedirs(PARTS, exist_ok=True)
    if not a.summarise:
        t0 = time.time()
        tasks0 = [(s, f) for s in ["all", "slender"] for f in ["CSA_S806_12", "XGB", "MLP", "SVR"]]
        tasks = [(s, k) for k in range(a.reps) for s in ["all", "slender"]]
        todo0 = [t for t in tasks0 if not os.path.exists(os.path.join(PARTS, f"P0_{t[0]}_{t[1]}.csv"))]
        todo = [t for t in tasks if not os.path.exists(os.path.join(PARTS, f"{t[0]}_seed{t[1]:03d}.csv"))]
        with Pool(a.procs) as pool:
            for _ in pool.imap_unordered(apparent_task, todo0): pass
            it = pool.imap_unordered(run_task, todo)
            done = 0
            for _ in it:
                done += 1
                if time.time() - t0 > a.budget:
                    pool.terminate(); break
        left = len([t for t in tasks if not os.path.exists(os.path.join(PARTS, f"{t[0]}_seed{t[1]:03d}.csv"))])
        print(f"done this call: {done}; tasks left: {left}; elapsed {time.time()-t0:.0f}s")
