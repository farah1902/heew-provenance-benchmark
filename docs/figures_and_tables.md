# Figures and tables

Every figure and table: source code, data file, role in the paper. Plan in `docs/research_guide.md` §16.

| ID | Content | Code | Data file | Paper role | Status |
|---|---|---|---|---|---|
| Fig 1 | Provenance heatmap: 147 buildings × 3,287 days per metered variable, coloured by family (D > S > Q > M > P) | `tools/make_nb1_provenance.py` (NB1 §7) | `results/nb1_provenance/provenance_codes.npz`, `zero_flags.npz` → `figures/fig1_provenance_heatmap.{png,pdf}` | §3 Data: where the curation sits | done (P4) |
| Fig 2 | Synthetic share (φ pooled by year) and deleted share by variable × aggregate (Total, CN01–CN04) × year, log axis | NB1 §8 | `results/nb1_provenance/curated_share_by_year.csv` → `figures/fig2_curated_share.{png,pdf}` | §3 Data: how much of each aggregate is curated | done (P4) |
| Fig 3 | Episode panels K1 (region Electricity, 2021-05-17 to 05-21), K3 (BN144 PV, week of 2019-11-21), K4 (BN106 Cooling 2014–2016): raw vs published | NB1 §9 | `results/nb1_provenance/figures/fig3_episodes.{png,pdf}` | §3 Data: what the interventions look like | done (P4) |
| Tab 2 | Provenance typology with counts: codes 0–6, Z, A (per metered variable), W (weather), with examples | NB1 §6 | `results/nb1_provenance/tab2_typology.csv` | §3 Data | done (P4) |
| Tab 3 (part) | Data versions V0–V3: counts of truth, missing, filled-by-us, not-installed and Z/G/B/C cells per version × variable; EX members; aggregate hours missing and Magg; V1 aggregate fold rule | NB2 §7 (`src/versions.py::count_variable`) | `results/nb2_versions/versions_counts_buildings.csv`, `versions_counts_aggregates.csv`, `ex_members.csv`, `v1_aggregate_folds.csv` | §4 Methods: what each version contains | counts done (NB2); cleaners of §11 to add (NB3) |
| Tab S-CBDG2 (supplement) | C-BDG2 vs BDG2's released cleaned meters: agreement per meter, causes of the differences | `tools/check_cbdg2.py`, `tools/diagnose_cbdg2.py` | `results/cbdg2_check/agreement.csv`, `mismatch_summary.json` | §4 Methods / supplement: validation of the C-BDG2 cleaner | D25 gate run with the D24 guard: failed (F28); after D28 (no guard): passes; D28 residual in `gate_by_column_kind.csv` |
| Tab S-zero (supplement or Discussion) | Mostly-zero columns under HEEW's cleaning and S-H-ESD: θ = 0 columns, rounding-level columns, what each removes | `tools/mostly_zero_columns.py` | `results/mostly_zero/summary.json` | Discussion; NB3 false-outlier mechanism (F29) | data ready; table not drawn |
