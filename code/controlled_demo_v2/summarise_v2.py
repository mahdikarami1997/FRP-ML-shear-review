"""Summarise controlled demonstration v2: table, paired differences and Fig. 10 (v2)."""
import os, glob, json, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, ".."))
import figdata
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8, 'savefig.dpi': 300})
D = pd.concat([pd.read_csv(f) for f in glob.glob(os.path.join(HERE, 'parts', '*.csv'))], ignore_index=True)
D.to_csv(os.path.join(HERE, 'results_per_rep_v2.csv'), index=False)
rows = []
for (sub, m, p), g in D.groupby(['subset', 'model', 'protocol']):
    rows.append(dict(subset=sub, model=m, protocol=p, n_repetitions=len(g), n_test_median=g.n_test.median(),
                     **{f'{k}_{s}': getattr(g[k], f)() if s == 'median' else g[k].quantile(.25 if s == 'q25' else .75)
                        for k in ['R2', 'RMSE', 'MAPE', 'mean_ratio', 'cov_ratio'] for s, f in [('median', 'median'), ('q25', None), ('q75', None)]}))
T = pd.DataFrame(rows); T.to_csv(os.path.join(HERE, 'T_controlled_demo_v2.csv'), index=False)
S = D[D.protocol != 'P0_apparent_all_data'].pivot_table(index=['subset', 'seed'], columns=['model', 'protocol'], values=['R2', 'MAPE'])
paired = {}
for sub in ['all', 'slender']:
    s = S.loc[sub]
    for m in ['XGB', 'MLP', 'SVR']:
        d12 = s[('R2', m, 'P1_leaky_tuned_on_test')] - s[('R2', m, 'P2_random_split')]
        d24 = s[('MAPE', m, 'P4_study_grouped')] - s[('MAPE', m, 'P2_random_split')]
        r24 = s[('R2', m, 'P2_random_split')] - s[('R2', m, 'P4_study_grouped')]
        vc4 = s[('MAPE', m, 'P4_study_grouped')] - s[('MAPE', 'CSA_S806_12', 'P4_study_grouped')]
        vc2 = s[('MAPE', m, 'P2_random_split')] - s[('MAPE', 'CSA_S806_12', 'P2_random_split')]
        paired[f'{sub}|{m}'] = dict(P1_minus_P2_R2_median=round(float(d12.median()), 3), P2_minus_P4_R2_median=round(float(r24.median()), 3),
                                    P4_minus_P2_MAPE_median=round(float(d24.median()), 1), P4_worse_than_P2_in=int((d24 > 0).sum()),
                                    ML_minus_CSA_MAPE_P2_median=round(float(vc2.median()), 1), ML_better_than_CSA_P2_in=int((vc2 < 0).sum()),
                                    ML_minus_CSA_MAPE_P4_median=round(float(vc4.median()), 1), ML_better_than_CSA_P4_in=int((vc4 < 0).sum()))
json.dump(paired, open(os.path.join(HERE, 'paired_differences_v2.json'), 'w'), indent=1)

# Fig. 10 v2
PROT = ['P1_leaky_tuned_on_test', 'P2_random_split', 'P3_replicate_grouped', 'P4_study_grouped']
LAB = ['P1\nRandom,\ntuned on test', 'P2\nRandom,\nclean tuning', 'P3\nReplicates\ngrouped', 'P4\nWhole papers\nheld out']
MOD = [('XGB', 'XGBoost', '#2166ac'), ('MLP', 'ANN (MLP)', '#b2182b'), ('SVR', 'SVR (RBF)', '#4d9221')]
fig, axs = plt.subplots(2, 2, figsize=(7.4, 6.2), sharex=True)
for r_, (sub, subl) in enumerate([('all', 'All beams (n = 451)'), ('slender', 'Slender beams, a/d ≥ 2.5 (n = 354)')]):
    for c_, (met, ml) in enumerate([('R2', 'R² on unseen beams'), ('MAPE', 'MAPE on unseen beams (%)')]):
        ax = axs[r_, c_]
        for k, (m, mlab, col) in enumerate(MOD):
            data = [D[(D.subset == sub) & (D.model == m) & (D.protocol == p)][met].values for p in PROT]
            pos = np.arange(4) + (k - 1) * 0.25
            bp = ax.boxplot(data, positions=pos, widths=0.2, patch_artist=True, showfliers=False, medianprops=dict(color='k', lw=1))
            for b in bp['boxes']: b.set(facecolor=col, alpha=.55, edgecolor=col)
            for w in bp['whiskers'] + bp['caps']: w.set(color=col)
            p0 = D[(D.subset == sub) & (D.model == m) & (D.protocol == 'P0_apparent_all_data')][met].values[0]
            ax.plot([-0.55], [p0], marker='<', color=col, ms=5, clip_on=False)
        cs = [D[(D.subset == sub) & (D.model == 'CSA_S806_12') & (D.protocol == p)][met].median() if p != PROT[0] else np.nan for p in PROT]
        ax.plot(np.arange(4), cs, ls='none', marker='D', color='#555555', ms=5, mfc='white', label='CSA S806-12 (median)')
        if met == 'R2': ax.set_ylim(-0.2, 1.02)
        ax.set_ylabel(ml); ax.set_title(subl, fontsize=8, loc='left'); ax.grid(axis='y', color='#e5e5e5', lw=.6)
        for sp in ['top', 'right']: ax.spines[sp].set_visible(False)
for ax in axs[1]: ax.set_xticks(range(4)); ax.set_xticklabels(LAB, fontsize=7)
h = [plt.Rectangle((0, 0), 1, 1, fc=c, alpha=.55, ec=c) for _, _, c in MOD] + [plt.Line2D([], [], ls='none', marker='D', color='#555555', mfc='white'), plt.Line2D([], [], ls='none', marker='<', color='#333')]
fig.legend(h, [l for _, l, _ in MOD] + ['CSA S806-12 (median, same test beams)', 'Accuracy on the training data (P0)'], ncol=3, loc='lower center', fontsize=7, frameon=False)
fig.tight_layout(rect=(0, 0.07, 1, 1)); p = os.path.join(HERE, 'Fig_controlled_demo_v2.png'); fig.savefig(p); plt.close(fig)
figdata.save(p, {'summary': T, 'paired': pd.DataFrame(paired).T.reset_index(names='subset|model'), 'per_rep': D}, 'summarise_v2.py',
             'Box plots (100 repetitions) of R2 and MAPE on unseen beams for three model families under protocols P1-P4, for all beams and the slender subset; diamonds = CSA S806-12 median on the same test beams; triangles = accuracy on the training data (P0).',
             'Sheet per_rep: one row per subset x seed x model x protocol.')
print(json.dumps(paired, indent=1))
