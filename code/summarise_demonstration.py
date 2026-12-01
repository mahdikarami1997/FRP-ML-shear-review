"""Summarise the controlled demonstration: medians and interquartile ranges over the
100 repetitions, and paired comparisons between protocols and with CSA S806-12.
Reads parts/*.csv written by controlled_demonstration.py and writes
../results/controlled_demonstration_results.xlsx (sheets: summary, paired, per_repetition)."""
import os, glob
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
D = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(HERE, 'parts', '*.csv')))], ignore_index=True)
D = D.sort_values(['subset', 'model', 'protocol', 'seed']).reset_index(drop=True)
rows = []
for (sub, m, p), g in D.groupby(['subset', 'model', 'protocol']):
    rows.append(dict(subset=sub, model=m, protocol=p, n_repetitions=len(g), n_test_median=g.n_test.median(),
                     **{f'{k}_{s}': getattr(g[k], f)() if s == 'median' else g[k].quantile(.25 if s == 'q25' else .75)
                        for k in ['R2', 'RMSE', 'MAPE', 'mean_ratio', 'cov_ratio'] for s, f in [('median', 'median'), ('q25', None), ('q75', None)]}))
T = pd.DataFrame(rows)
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
P = pd.DataFrame(paired).T.reset_index(names='subset|model')
out = os.path.join(HERE, '..', 'results', 'controlled_demonstration_results.xlsx')
with pd.ExcelWriter(out) as w:
    T.to_excel(w, sheet_name='summary', index=False)
    P.to_excel(w, sheet_name='paired', index=False)
    D.to_excel(w, sheet_name='per_repetition', index=False)
print('written:', os.path.normpath(out))
