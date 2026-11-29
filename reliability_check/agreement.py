"""Agreement between a blind audit export and the existing ratings (final and AI first pass).
Usage: python agreement.py exports/<file>.json
Writes agreement_<reviewer>.csv / _disagreements.csv next to this script.
"""
import json, sys, math, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
WB = os.path.join(ROOT, '04_Extraction', 'FRP_Shear_Extraction_v1.xlsx')
SENS = os.path.join(ROOT, '04_Extraction', 'sensitivity_D2h.json')
MAP = {'T1': 'E1', 'T2': 'E2', 'I1': 'F1', 'I2': 'F2'}
CRIT = ['B2', 'D2', 'D4']
ORD = {'No': 0, 'Partly': 1, 'Yes': 2}

def norm(x):
    if x is None or (isinstance(x, float) and math.isnan(x)) or str(x).strip() in ('', 'NA', 'N/A', 'nan'):
        return 'NA'
    return str(x).strip()

def kappa(a, b, cats):
    n = len(a)
    if n == 0: return np.nan
    po = np.mean([x == y for x, y in zip(a, b)])
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan

def ac1(a, b, cats):
    n, q = len(a), len(cats)
    if n == 0 or q < 2: return np.nan
    po = np.mean([x == y for x, y in zip(a, b)])
    pi = [(a.count(c) + b.count(c)) / (2 * n) for c in cats]
    pe = sum(p * (1 - p) for p in pi) / (q - 1)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan

def wkappa(a, b):
    """Linear-weighted kappa on pairs where both are ordinal (Yes/Partly/No)."""
    pr = [(ORD[x], ORD[y]) for x, y in zip(a, b) if x in ORD and y in ORD]
    if len(pr) < 2: return np.nan, 0
    k = 3; O = np.zeros((k, k))
    for x, y in pr: O[x, y] += 1
    O /= O.sum(); E = np.outer(O.sum(1), O.sum(0))
    W = np.array([[abs(i - j) / (k - 1) for j in range(k)] for i in range(k)])
    return 1 - (W * O).sum() / (W * E).sum(), len(pr)

def wilson(x, n):
    if n == 0: return (np.nan, np.nan)
    z = 1.96; p = x / n; c = (p + z*z/(2*n)) / (1 + z*z/n); h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    return c - h, c + h

def risk(b2, d2, d4):
    v = [b2, d2, d4]
    if 'No' in v: return 'High'
    if 'Unclear' in v: return 'Unclear'
    return 'Low'

def main(path):
    o = json.load(open(path)); rev = o['reviewer']; ans = o['answers']
    R = pd.read_excel(WB, 'Ratings'); F = pd.read_excel(WB, 'Flags')
    R['code'] = R['Item'].map(lambda c: MAP.get(c, c))
    sens = json.load(open(SENS))['D2_without_h']
    rows = []
    for sid, a in ans.items():
        for code, v in a['items'].items():
            m = R[(R['Study ID'] == sid) & (R['code'] == code)]
            fin = norm(m['Final rating (used)'].iloc[0]) if len(m) else 'NA'
            ai = norm(m['AI rating'].iloc[0]) if len(m) else 'NA'
            if code == 'D2' and sid in sens:  # compare without rule h (main analysis, option a)
                fin = sens[sid]
            rows.append(dict(study=sid, kind='item', code=code, crit=code in CRIT, audit=norm(v.get('r')), final=fin, ai=ai,
                             audit_evidence=v.get('e', ''), audit_page=v.get('p', '')))
        for code, v in a['flags'].items():
            if code == 'F-SCOPE-OWN':
                fin = ai = 'NEW'
            else:
                m = F[F['Study ID'] == sid]
                fin = ai = norm(m[code].iloc[0]) if len(m) and code in F.columns else 'NA'
            au = norm(v.get('r'))
            if code == 'F-REFIT' and au == 'NA': au = 'No'   # form allowed NA; workbook codes 'not applicable' as No for this flag
            rows.append(dict(study=sid, kind='flag', code=code, crit=False, audit=au, final=fin, ai=ai,
                             audit_evidence=v.get('n', ''), audit_page=''))
    D = pd.DataFrame(rows)
    out = []
    def block(name, sub, ref):
        sub = sub[(sub[ref] != 'NEW')]
        a, b = list(sub['audit']), list(sub[ref]); cats = sorted(set(a) | set(b)); n = len(a); x = sum(p == q for p, q in zip(a, b))
        lo, hi = wilson(x, n); wk, nw = wkappa(a, b)
        out.append(dict(group=name, reference=ref, n=n, agree=x, pct=round(100*x/n, 1) if n else np.nan,
                        ci95=f"{100*lo:.0f}-{100*hi:.0f}" if n else '', kappa=round(kappa(a, b, cats), 3), ac1=round(ac1(a, b, cats), 3),
                        weighted_kappa=round(wk, 3) if not np.isnan(wk) else np.nan, n_ordinal=nw))
    for ref in ['final', 'ai']:
        I = D[D.kind == 'item']
        block('All 21 items', I, ref); block('Critical items (B2, D2, D4)', I[I.crit], ref); block('Non-critical items (18)', I[~I.crit], ref)
        Rr = I[I.code.str[0].isin(list('ABCDEF'))]
        for t, codes in [('Reporting items (12)', ['A1','A2','A3','A4','B1','B3','C1','D1','D3','E1','E2','F2']),
                         ('Other evaluation items (A5,D5-D7)', ['A5','D5','D6','D7']), ('Quality items (D8,F1)', ['D8','F1'])]:
            block(t, I[I.code.isin(codes)], ref)
        Fl = D[(D.kind == 'flag') & (D.code != 'F-SCOPE-OWN')]
        block('12 existing flags', Fl, ref)
        for c in sorted(Fl.code.unique()): block('  flag ' + c, Fl[Fl.code == c], ref)
    # overall risk (without rule h)
    rk = []
    for sid in ans:
        g = D[(D.study == sid) & D.crit].set_index('code')
        rk.append(dict(study=sid, audit=risk(*[g.loc[c, 'audit'] for c in CRIT]), final=risk(*[g.loc[c, 'final'] for c in CRIT])))
    RK = pd.DataFrame(rk); a, b = list(RK.audit), list(RK.final); x = sum(p == q for p, q in zip(a, b)); lo, hi = wilson(x, len(a))
    out.append(dict(group='Overall risk class (without rule h)', reference='final', n=len(a), agree=x, pct=round(100*x/len(a), 1),
                    ci95=f"{100*lo:.0f}-{100*hi:.0f}", kappa=round(kappa(a, b, ['High','Unclear','Low']), 3), ac1=round(ac1(a, b, ['High','Unclear','Low']), 3)))
    T = pd.DataFrame(out); tag = rev.replace(' ', '_')
    T.to_csv(os.path.join(HERE, f'agreement_{tag}.csv'), index=False)
    D[D.audit != D.final].to_csv(os.path.join(HERE, f'disagreements_{tag}_vs_final.csv'), index=False)
    RK.to_csv(os.path.join(HERE, f'risk_{tag}.csv'), index=False)
    pd.set_option('display.width', 200); print(T.to_string(index=False)); print(RK.to_string(index=False))
    print('\nF-SCOPE-OWN (new flag):', D[D.code == 'F-SCOPE-OWN'].audit.value_counts().to_dict())
    print('Rule h:', {s: ans[s]['h'] for s in ans})

if __name__ == '__main__':
    main(sys.argv[1])
