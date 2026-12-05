# Data dictionary

Every output file and column. Add a row whenever a file is created.

| File | Columns | Description | Written by |
|---|---|---|---|
| `results/audit/imputation_mask.npz` | keys `E`, `PV`, `C`, `H`: int8 arrays (147, 78,888), rows BN001…BN147, columns hours 2014-01-01 00:00 … 2022-12-31 23:00 | provenance code per cell: 0 unchanged, 1 filled from empty, 2 filled from −0.01 code, 3 replaced value, 4 deleted to −1, 5 placeholder over empty, 6 placeholder over code | `src/audit/a05_imputation.py` |
| `results/audit/imputation_mask_summary.csv` | file, variable, counts per code, filled_total, filled share, filled per year | one row per building × metered variable | `src/audit/a05_imputation.py` |
| `results/audit/region_filled_share_hourly.csv.gz` | hourly share of each region/community series that comes from filled cells | Eq. 4 of the guide, per hour | `src/audit/a05_imputation.py` |
| `results/audit/per_building_summary.csv` | one row per file (153), all per-file audit metrics | built after a05b | `src/audit/a10_per_building.py` |
| `results/audit/out/sec*.md`, `sec*.json`, `sec*_*.csv` | per-section tables and numbers of the audit report | inputs of `a11_build_report.py` | `src/audit/a01`–`a09`, `a05c` |
| `results/audit/paper/table1_transcribed.csv`, `table4_ranges.csv` | paper Table 1 (load codes, PV ticks) and Table 4 ranges | PV ticks transcribed by eye from the page image | `src/audit/a_paper_tables.py` |
| `results/audit/repro_check.json` | hash, sec5_1, report_tables | P3 gate check against `docs/HEEW_audit.md` | `tools/check_audit_repro.py` |
| `results/audit/cache/` (git-ignored) | `{cleaned,raw}_{E,PV,C,H,TE,GHG}.npy` (152, 78,888) float64; weather pickles; file/column/time tables; `zip_sha256.txt` | numeric cache of every CSV, ≈ 1.1 GB | `src/audit/a00_build_cache.py` |
| `results/audit/HEEW_audit.md` | — | the audit report rebuilt from this repository (compare with `docs/HEEW_audit.md`) | `src/audit/a11_build_report.py` |
| `results/audit/out/sec5_repro*.json/csv` | per file × column: n_diff, n_diff_gt_0.0015, max_abs_diff | re-run of the authors' code vs published files | `src/audit/a05b_run_authors_code.py` |
