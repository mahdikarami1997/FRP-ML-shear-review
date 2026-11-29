# Rule clarifications decided by M. Karamipour (22 Nov 2026)
Apply to Table S3/S5 and to all 73 studies in the re-check.

## 1. F1 Physical consistency
- Importance rankings, correlation bars or SHAP bar charts without comparing the direction of effect with mechanics/codes → **No**.
- Parametric/SHAP/PDP study over ≥2 key variables where the authors state the trends match expected behaviour (even without explicit mechanical reasoning) → **Yes** (S022 Yes).
- Closed-form equations: comparing fitted exponents/terms with codes or mechanics WITHOUT examining the model's response → **does not count** (S074 F1 → No; referee had Partly).
- Stirrup ratio and stirrup modulus = **one** key variable ("stirrups") (S073 Partly).

## 2. F2 Range of validity
- A sentence restricting use to the database/training ranges + the ranges given in a table (statistics table allowed) = explicit range of validity → Yes if limitations are also discussed (S004, S020, S028, S071, S073 Yes).
- Explicit numerical ranges tied to validity count even if phrased conditionally (S060 Yes); vague accuracy claims ("reliably within the range of test data") do not (S063 Partly).

## 3. D8 Overfitting
- (a) Any sentence interpreting the train–test gap counts as "discussed", regardless of tone (overstatement → F-SPIN). S022, S051, S071 Yes.
- (b) A control tuned on the test set or on all data still counts as a control for D8 (leakage is penalized under D2). S063, S073 Yes; S041 Partly; S060 → Partly (complexity chosen on test MSE counts as control; gap not discussed).
- (c) Controls on an intermediate learner or a pre-training stage do not count ("for the final model"). S028 No.

## 4. F-DUP Possible duplicate specimens
- Set only when two cited reports evidently cover the same test programme (titles/descriptions, or known re-publication pairs such as Yost 2001 / Gross 2003, El-Sayed 2006a/b). Several reports by one group on different test series → not flagged (S035, S047, S020 to re-check under this rule).
- Replicates explicitly averaged by the authors are not duplicates (S041 No).
- Inherited databases: rate only what the study itself shows; no external knowledge imputed (S071 No).
- If an available specimen-level list shows no duplicated beams, the flag is not set even if overlapping reports are cited (S056 No; S063 to re-check against its own Table 3).

## 5. F-BASE Unequal comparison with other ML models
- Only ML models trained by the authors in the study count; published ML models applied/quoted as published are appraised under D6 → NA if they are the only ML comparators (S022 NA, S073 NA).
- Set only on positive evidence: different splits/folds, or comparators run with defaults/fixed settings while the final model was tuned. Unreported comparator tuning alone → not flagged (S021 No).
- Classical regression equations (e.g., power-law fitted in Excel Solver) are not an ML family for this flag (S035 NA).

## 6. C1 Target defined
- Mixed beams with/without stirrups are ambiguous only if it is unclear whether total capacity or concrete contribution is predicted; explicit total capacity (e.g., Vu = Vc + Vs, kN) → Yes (S001, S056, S074 Yes).
- Any name/unit conflict anywhere in the paper (text, tables or figure axes) → Partly (S050 Partly).
- Target named in conflicting ways → Partly. S021 Partly on the paper's own naming; the finding that its values ≈ total load (from other studies' data) is kept as a note only.

## 7. F-RUN Single run / F-SEL Selective presentation
- F-RUN (a): a single random split or CV fold assignment is not a stochastic procedure; deterministic final models → NA (S004, S051 NA).
- F-RUN (b): runs with different settings (trial-and-error tuning) are not repeats; repeats = same configuration re-run (seeds). S037, S047 F-RUN → Yes (differs from referee).
- F-RUN (c): only the final model counts; stochastic comparators ignored (S021 NA).
- F-SEL (d): choosing among different configurations is tuning (appraised under D2/D3), not selective presentation. F-SEL = best fold/split/seed of the same configuration, unspecified "typical" run, or edited test set. S037 F-SEL → No; S051, S063, S047 No; S050 Yes (best split proportion); S060 Yes (re-run until threshold).

## 8. E1 Reproducibility
- An equation or published weights shown (by recomputation) not to reproduce the reported results → Partly ("equation missing some constants"). Methods must state this was applied where positive evidence exists; not all 73 equations were recomputed. S037 Partly, S020 Partly.
- An undefined variable in the equation → Partly (S028).
- S020 unit of assessment = ANN (highlighted in abstract/conclusions): E1 Partly, E2 No.
- S037 (co-author): E1 Partly as for any study; Dr Sharifi to be informed (possible missing constant / erratum). Rating reflects the paper as published.

## 9. E2 Software, versions and seeds
- Modelling software counts even if given only as a reference, when evidently used (S074 Partly).
- A plotting/interface-only library does not count (S002 No).
- The "best of N runs" clause applies only when software is named; nothing named → No (S022 No).

## 10. A2 Selection criteria
- Either half of (ii) "member type and loading" and of (iv) "reinforcement and concrete" counts (S001 Yes; S004 → Yes: (i) shear failures + (ii) rectangular beams + (iv) SFCB).
- A sentence stating what the whole database consists of counts as scope for (ii)/(iv); a composition table alone does not (S051 Partly, S071 Partly).
- A numerical a/d limit shown in a scope figure counts (S047 Yes).

## 11. F-REFIT
- A hold-out split described but never evaluated does not count as an evaluation; if only CV results are reported and no final refit is described → Yes (S041 Yes).
- Rule text cleaned: "No when a hold-out evaluation is reported" (NA no longer used).

## 12. Rule h counting
- Count exactly identical input vectors only (as for all existing rule-h studies). S060 → "Applies, ≤25%" (6.1%).
- The same physical beam entered twice with differing recorded inputs is a duplication issue → F-DUP (S060 F-DUP Yes).

## 13. F-SCOPE-OWN (new flag)
- The paper's own data or text must show that out-of-scope records were included; source-level evidence alone is not enough (S035 No, S004 No). S051 Yes (steel bars 5.96% vs stated FRP-only).
- Values exactly on the stated limit are not flagged; only values clearly beyond it (S074 No).

## 14. Round A (after re-check of 51 studies)
- F-SCOPE-OWN: titles of cited sources are source-level evidence → not enough (S007, S016 No).
- F-SCOPE-OWN: declared one-way slabs / slab strips in a "beams" database are not flagged unless the paper explicitly excludes slabs (S064, S015, S018, S029 No).
- F-SCOPE-OWN: "slender" without a numerical limit = a/d ≥ 2.5 by convention; records clearly below are flagged; 2.5 itself not flagged (S031, S039 Yes).
- F-DUP: a known re-publication pair (e.g., Yost 2001 / Gross 2003) cited with no specimen list to exclude double entry → Yes (S003, S052); S020 Kilpatrick 2005/2006 pair → Yes.

## 15. Round B
- C1: N vs kN for the same target quantity counts as a unit conflict → Partly (S081 Partly; S012 → Partly; S042 Partly). Consistency check needed for audit studies with N/kN (e.g., S063).
- C1 covers the target and its accuracy metrics: name typos ("total deflection") and metric-unit typos (MAE in MPa) → Partly (S010, S032). Input-unit slips → F-INC, not C1.
- E1: a conventional undefined symbol (Ec) or one resolved by the paper's worked example is not a defect → Yes (S077 → Yes; S055 Yes). Only undefined AND ambiguous variables → Partly (S028, S062).
- E1: coefficient printed differently in text vs equation → Partly (S079 → Partly).

## 16. Round C
- E2: software named in supplement code counts (S044 Partly); function names (trainlm, purelin) or an algorithm citation ("XGBoost [ref]") do not (S048, S016 No).
- F1: a multi-variable parametric/SHAP-dependence study describing trend directions without a mechanics comparison → Partly (S044 Partly; consistency check S009 in audit set).
- F1: importance bars + text explaining direction mechanically → No (S010, S061).
- D8: a sentence counts as interpreting the gap only if it compares training with testing for the final model (S018 counts; S052 "all high" does not; S045 comparator-only does not).

## 17. Round D
- S049 unit of assessment = GBR1 (consistent with its critical ratings); E1 No.
- F-REFIT: no CV and no hold-out (fit on all data) → No (S008, S081).
- F-SEL: best of several seeded runs kept in multi-start optimisation → Yes (S027).
- F-RUN: XGBoost/GBR with unreported subsampling = library defaults, deterministic → NA.
- F-BASE: same family with different optimisers (GA-ANN vs PSO-ANN) → NA (S018).
- F-DUP vs rule h: identical inputs with different measured V = replicates (rule h); F-DUP needs the same beam twice (identical outputs too) or a re-publication pair (S029, S044 No).
- F2: "can be reliably used ... in these ranges" = vague accuracy claim, not a limit (S062 No); "may not demonstrate accuracy when extrapolating beyond this range" restricts use (S011 counts).

## Consistency changes in the 22 audit studies from rounds A–D
- S063 C1 → Partly (Vcf in N in Table 3, kN in text/figures; rule B1).
- S009 F1 → Partly (SHAP directions for several variables without mechanics comparison; rule C2).
- S063 F-DUP → No (Table 3 shows distinct Gross 2003 and Yost 2001 beams); S020 F-DUP Yes (rule A4).

## 18. Revisions after confirmation (23 Nov)
- E2 (revises §9): any named software counts, including a plotting/interface library or software used for a co-proposed model → Partly when versions/seeds missing (S002 Partly, S020 Partly). Function names and algorithm citations still do not count (§16).
- D8 (§16 kept): S018 Yes (architecture chosen on MSE = control; "compatible with training and testing" compares training and testing).
- S037 F-RUN Yes (§7b) and F-SEL No (§7d) confirmed.
