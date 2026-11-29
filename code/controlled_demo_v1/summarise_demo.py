"""Summary table + figure for the controlled demonstration (reads results_per_rep.csv)."""
import os, json
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = pd.read_csv(os.path.join(HERE, "results_per_rep.csv"))
order = ["P1_leaky_tuned_on_test", "P2_random_split", "P3_replicate_grouped", "P4_study_grouped"]
labels = ["P1\nrandom split,\ntuned on test", "P2\nrandom split,\nclean tuning",
          "P3\nreplicates\ngrouped", "P4\nwhole studies\nheld out"]
app = d[d.protocol == "P0_apparent_all_data"].iloc[0]

rows = []
for p in ["P0_apparent_all_data"] + order:
    s = d[d.protocol == p]
    r = {"protocol": p, "n_repetitions": len(s), "n_test_median": float(s.n_test.median())}
    for m in ["R2", "RMSE", "MAPE", "mean_ratio", "cov_ratio"]:
        r[f"{m}_median"] = round(float(s[m].median()), 3)
        r[f"{m}_q25"] = round(float(s[m].quantile(.25)), 3)
        r[f"{m}_q75"] = round(float(s[m].quantile(.75)), 3)
    rows.append(r)
tab = pd.DataFrame(rows)
tab.to_csv(os.path.join(HERE, "T_controlled_demo.csv"), index=False)

# paired comparisons per seed
paired = {}
for m in ["R2", "MAPE", "cov_ratio"]:
    w = d[d.protocol != "P0_apparent_all_data"].pivot(index="seed", columns="protocol", values=m).dropna()
    paired["n_paired_seeds"] = len(w)
    for p in order[:3]:
        diff = w[p] - w["P4_study_grouped"]
        paired[f"{m}: {p} minus P4"] = {"median": round(float(diff.median()), 3),
                                        "share_of_seeds_where_P_better": round(float(
                                            (diff > 0).mean() if m == "R2" else (diff < 0).mean()), 2)}
    diff = w["P1_leaky_tuned_on_test"] - w["P2_random_split"]
    paired[f"{m}: P1 minus P2"] = {"median": round(float(diff.median()), 3)}
json.dump(paired, open(os.path.join(HERE, "paired_differences.json"), "w"), indent=2)

fig, ax = plt.subplots(1, 2, figsize=(7.4, 3.4), dpi=300)   # restyled 20 Nov 2026 (same style as Fig. 7)
FC = ["#c6dbef", "#c6dbef", "#c6dbef", "#6baed6"]; EC = ["#2171b5", "#2171b5", "#2171b5", "#08306b"]
for a, m, yl, tt in [(ax[0], "R2", "$R^2$ on unseen beams", "(a) Coefficient of determination"), (ax[1], "MAPE", "MAPE on unseen beams (%)", "(b) Mean absolute percentage error")]:
    data = [d.loc[d.protocol == p, m].values for p in order]
    bp = a.boxplot(data, widths=0.5, showfliers=False, patch_artist=True, medianprops=dict(color="#08306b", lw=1.6),
                   whiskerprops=dict(color="#2171b5"), capprops=dict(color="#2171b5"))
    for b_, fc, ec in zip(bp["boxes"], FC, EC): b_.set_facecolor(fc); b_.set_edgecolor(ec)
    for i, v in enumerate(data, 1):
        a.scatter(np.random.default_rng(i).normal(i, 0.06, len(v)), v, s=6, alpha=0.45, color="#08306b", lw=0, zorder=3)
        med = np.median(v); a.text(i + 0.3, med, f"{med:.2f}" if m == "R2" else f"{med:.0f}%", fontsize=6.5, va="center", color="#08306b")
    a.axhline(app[m], ls="--", color="#525252", lw=0.9)
    a.text(0.55, app[m] + (0.015 if m == "R2" else 0.8), f"Accuracy on the training data (P0): {app[m]:.2f}" if m == "R2" else f"Accuracy on the training data (P0): {app[m]:.0f}%",
           color="#525252", fontsize=6.3, va="bottom", ha="left")
    a.set_xticks(range(1, 5)); a.set_xticklabels(["P1\nRandom,\ntuned on test", "P2\nRandom,\nclean tuning", "P3\nReplicates\ngrouped", "P4\nWhole papers\nheld out"], fontsize=6.5)
    a.set_ylabel(yl, fontsize=8); a.set_xlim(0.5, 4.75); a.tick_params(axis="y", labelsize=7)
    a.set_title(tt, fontsize=8, loc="left")
    a.yaxis.grid(True, color="#e5e5e5", lw=.6); a.set_axisbelow(True)
    for sp in ["top", "right"]: a.spines[sp].set_visible(False)
    if m == "R2":
        a.set_ylim(-0.5, 1.08)
        for i, v in enumerate(data, 1):
            k = int((v < -0.5).sum())
            if k:
                a.text(i, -0.45, f"{k} below", fontsize=6, ha="center", color="gray")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "Fig_controlled_demo.png"))
import sys; sys.path.insert(0, os.path.join(HERE, ".."))
import figdata   # rule 18 Nov 2026: every figure gets a <name>_data.xlsx
figdata.save(os.path.join(HERE, "Fig_controlled_demo.png"),
             {"per_repetition": d, "summary_median_IQR": tab,
              "paired_by_seed": pd.DataFrame([(k, *(v.values() if isinstance(v, dict) else [v])) for k, v in paired.items()])},
             "controlled_demo/summarise_demo.py",
             "Box plots (100 repetitions) of test R2 and test MAPE under protocols P1-P4; dashed red line = P0 apparent accuracy on all data. R2 axis cut at -0.5 (count of lower points written under the box).",
             "Sheet per_repetition: one row per protocol x seed; box per protocol of column R2 (left panel) and MAPE (right panel); P0 row = dashed line.")
print(tab[["protocol", "R2_median", "R2_q25", "R2_q75", "MAPE_median", "cov_ratio_median"]].to_string())
print(json.dumps(paired, indent=1))
