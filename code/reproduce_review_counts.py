"""Reproduce the main counts of the review (Results 3.5-3.6) from the shared ratings file.
Usage: python reproduce_review_counts.py ../data/FRP_ML_shear_review_ratings_75_studies.xlsx
"""
import sys
import pandas as pd

path = sys.argv[1] if len(sys.argv) > 1 else "../data/FRP_ML_shear_review_ratings_75_studies.xlsx"
s = pd.read_excel(path, sheet_name="ratings_summary")
ev = pd.read_excel(path, sheet_name="ratings_evidence")
CRIT = ["B2", "D2", "D4"]

def overall(row):
    vals = [row[c] for c in CRIT]
    if "No" in vals:
        return "High"
    if "Unclear" in vals:
        return "Unclear"
    return "Low"

s_main = s.copy(); s_main["D2"] = s["D2_without_rule_h"]
s["risk_recomputed"] = s_main.apply(overall, axis=1)
assert (s["risk_recomputed"] == s["overall_risk_main"]).all(), "overall risk does not match the rule"
assert (s.apply(overall, axis=1) == s["overall_risk_with_rule_h"]).all()
print("Studies:", len(s))
print("Overall risk (main analysis):", s["overall_risk_main"].value_counts().to_dict())
print("Overall risk with rule (h):", s["overall_risk_with_rule_h"].value_counts().to_dict())

R = ev[ev["type"] == "R"].copy()
pts = R["rating"].map({"Yes": 1.0, "Partly": 0.5, "No": 0.0, "Unclear": 0.0})
R["pts"] = pts
g = R[R["rating"] != "NA"].groupby("study")["pts"].agg(["sum", "count"])
comp = 100 * g["sum"] / g["count"]
print("Reporting completeness: median %.0f%% (IQR %.0f-%.0f%%)" % (comp.median(), comp.quantile(.25), comp.quantile(.75)))

items = ev.pivot(index="study", columns="item", values="rating")
for it in sorted(items.columns):
    vc = items[it].value_counts()
    print(it, {k: int(vc.get(k, 0)) for k in ["Yes", "Partly", "No", "Unclear", "NA"]})
