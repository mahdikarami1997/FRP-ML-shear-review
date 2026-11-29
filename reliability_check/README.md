# Reliability check (revision R1)

A random sample of 22 of the included studies (stratified by risk class; numpy default_rng seed 20261121) was re-rated on all 21 items and 13 flags by two Gemini models (Google; ReviewerA = Gemini 4 Neon, ReviewerB = Gemini 4 Hydrogen; 22-23 November 2026), each given only the full text and the rating form, without access to the existing ratings. No second human reviewer was involved.
Files: blind exports (JSON), agreement tables (vs existing ratings and between reviewers), agreement.py, adjudication of the critical items, final adjudication of all non-critical discrepancies (verify_all_final.csv), and the decision-rule clarifications (rule_clarifications.md).
