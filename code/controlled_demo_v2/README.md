# Controlled demonstration v2 (revision R1)

Run `python controlled_demo_v2.py --reps 100` (resumable; one CSV per subset and seed in parts/), then `python summarise_v2.py`.
Edit DB in controlled_demo_v2.py to point to ../../data/FRP_shear_database_v1.0.xlsx (sheet 'Database').

Models: XGBoost, MLP, SVR (RBF), trained on ln(V); 60 random configurations per model and run; protocols P0-P4; subsets: all 451 beams and slender beams (a/d >= 2.5, 354); baseline CSA S806-12 (phi_c = 1, lambda = 1, dv = 0.9d) on the same test beams. 100 repetitions (seeds 0-99).
