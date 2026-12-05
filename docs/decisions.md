# Decisions

One entry per decision, numbered D01, D02, … in order. Numbers are never reused or renumbered. An entry that changes
`docs/research_guide.md` is tagged **[guide deviation]**.

Template:
```markdown
### D<n> — <decision in one line> [<area>, <step>]
- **Request or reason:** <who asked, or what forced it (date)>.
- **Change:** <what was done, with file and function names>.
- **Alternatives considered:** <and why they were rejected, with evidence>.
- **Evidence:** <numbers, file paths>. **Code:** <location>.
```

---

### D01 — Topic: how dataset curation changes forecasting benchmarks (Idea 1) [scope, P1]
- **Request or reason:** P1 topic choice by the author, recorded in `docs/research_guide.md` §1 (v1.0, 2026-12-04).
- **Change:** the paper measures the effect of HEEW's own cleaning on forecasting accuracy and model rankings
  (contributions C1–C5 in guide §1).
- **Alternatives considered:** Idea 2, hierarchical forecasting under COVID; Idea 3, carbon-aware cooling. Both are
  kept for follow-up papers (guide §4).
- **Evidence:** the raw files and the authors' code reproduce the published files exactly (F01), which gives an exact
  cell-level provenance record; pattern-based detection cannot replace it (F10).

### D02 — Build every data version from the raw files; use the published files only as V0 [data, P1]
- **Request or reason:** `docs/HEEW_verdict.md` (conditional GO, 2026-12-02): do not use the published cleaned files
  as they are.
- **Change:** versions V1–V3 and HEEW-R are built from `raw data/` (guide §7). The published `cleaned data/` is
  version V0 only.
- **Alternatives considered:** starting from the published files and patching them. Rejected: real readings were
  deleted to −1 there (F05) and peaks were overwritten (F04), so the information is gone from those files.
- **Evidence:** `docs/HEEW_audit.md` §5.1, §5.2.

### D03 — The provenance mask is the exact raw/published diff, not a pattern-based guess [method, P1]
- **Request or reason:** guide §2 and §5.
- **Change:** codes 0–6 come cell by cell from raw vs published values (audit §5; `src/audit/a05_imputation.py`).
- **Alternatives considered:** detecting filled cells from their signatures (equal neighbours, linear segments).
  Rejected: precision 0.08–0.53 and recall 0.42–0.56 against the exact mask (F10).
- **Evidence:** `docs/HEEW_audit.md` §5.7.

### D04 — Emission and Total Energy are not forecasting targets [scope, P1]
- **Request or reason:** guide §8.
- **Change:** both columns are excluded as targets; they appear only in descriptive statistics.
- **Alternatives considered:** forecasting them like the metered loads. Rejected: both are deterministic functions of
  the metered columns (F08), so they add no information.
- **Evidence:** `docs/HEEW_audit.md` §7.1–7.2 (Total Energy fits 147 of 147 buildings within 0.001 mmBTU; Emission
  fits 147 of 147 within 0.001 t).

### D05 — Target scope in two tiers [scope, P1]
- **Request or reason:** guide §8 (targets and scope).
- **Change:** Tier A (all models): Electricity (146 BN, 4 CN, region) and Cooling (BN with data, 4 CN, region).
  Tier B (classical, LightGBM and naive models only): Heat (45 BN, CN03, region) and PV (46 BN, CN03). CN04 PV and
  CN02 PV appear only in RQ1 descriptive statistics.
- **Alternatives considered:** every series with every model. Rejected for compute and because heat and PV carry
  little measured signal at several levels (audit §6.4).
- **Evidence:** `docs/HEEW_audit.md` §3 (claim 7), §6.4.

### D06 — Missing inputs are filled for inputs only, with a mask channel; targets are never filled [method, P1]
- **Request or reason:** guide §7 ("Model inputs with missing values").
- **Change:** LightGBM uses NaN natively. Deep models get seasonal-naive-filled inputs plus a binary mask channel, and
  their loss is masked to measured targets (M = 1).
- **Alternatives considered:** filling targets. Rejected: that would re-create the evaluation contamination the paper
  measures.

### D07 — Splits: development fold 2017; test folds 2018–2022, expanding window [evaluation, P1]
- **Request or reason:** guide §8 (splits).
- **Change:** tune only on train 2014–2016 / validate 2017 (20 configurations per model). Test each year Y in
  2018–2022 with training on 2014 to Y−1.
- **Alternatives considered:** a single test year. Rejected: filled Electricity cells concentrate in 2021–2022 while
  PV and Cooling filled cells are mostly earlier (audit §5.3), so one year would hide part of the effect.

### D08 — Test folds and test seeds are run once [evaluation, P1]
- **Request or reason:** playbook rule 4; guide §8 and §11.
- **Change:** test folds (2018–2022) and injection test seeds (0–9) are run once, after the design is frozen.
- **Status:** *to be completed when spent* (date, commit, what was run).

### D09 — Repository layout, data handling and the audit port [infrastructure, P3]
- **Request or reason:** author's P3 request (2026-12-04): set up `heew-provenance-benchmark/` with the playbook
  layout, port the audit scripts into `src/audit/`, commit and push after each step.
- **Change:** own git repository (private GitHub remote `farah1902/heew-provenance-benchmark`), layout of playbook §5.
  Raw data, the HEEW paper PDF and the authors' code clone are git-ignored and rebuilt by `tools/get_data.py`, which
  checks the archive's SHA-256.
- **Alternatives considered:** committing the raw archive (244 MB). Rejected: guide §14 says the raw HEEW files are
  not redistributed; the hash pins the version instead.
- **Code:** `.gitignore`, `CLAUDE.md`.

### D10 — The audit scripts are ported with path changes only [infrastructure, P3]
- **Request or reason:** author's P3 request (2026-12-04): port the audit scripts into `src/audit/` and confirm they
  reproduce the audit's hash and §5.1 counts (guide §17, P3 gate).
- **Change:** the 16 scripts of the P0 `audit/` folder are copied to `src/audit/`. Changes: (1) `common.py` paths now
  point to `data/raw/` (archive and extracted folders), `data/external/` (authors' code, paper PDF) and
  `results/audit/` (outputs); `SRC` is the scripts folder; (2) prose paths in the generated report say
  `results/audit/…` and `src/audit/…`; (3) `a11` writes `results/audit/HEEW_audit.md` (the reference copy in
  `docs/` is never overwritten); (4) `a05b` stores its work folder and step folders relative to the repository so no
  local path reaches committed results, and `a05c` resolves it against the repository; (5) line endings normalised to
  LF; (6) `a05b` writes its comparison CSVs to `OUT` (it had a script-relative `out/` path the first port missed; the
  first a05b run failed at that write, after the authors' scripts had finished). No computation was changed.
- **Alternatives considered:** rewriting the audit as modules now. Rejected for P3: the gate is reproduction, and a
  rewrite would need its own verification. Modules come in P4 (`src/provenance.py`).
- **Evidence:** `tools/check_audit_repro.py` → `results/audit/repro_check.json` (F11). **Code:** `src/audit/`,
  `tools/get_data.py`, `tools/check_audit_repro.py`.

### D11 — Licences: HEEW-R may be released under CC BY 4.0; BDG2 version still to choose [licences, P3]
- **Request or reason:** author's P3 request (2026-12-04) and guide §14/§18 ("check HEEW and BDG2 licences in P3").
- **Change:** `docs/licences.md` records each licence with its source. HEEW data: CC BY 4.0 (figshare API, article
  28425647 v1). HEEW code: MIT (LICENSE in commit 3d8575f). BDG2: CC BY-SA on GitHub (LICENSE file; GitHub API
  `NOASSERTION`) but CC BY 4.0 on the Zenodo v1.0 release (10.5281/zenodo.3887306).
- **Consequence:** the guide §14 plan holds for HEEW: derived files under CC BY 4.0 with attribution and a statement
  of changes; raw HEEW files not redistributed. **Open for the author before NB6:** pin BDG2 to the Zenodo v1.0
  archive (CC BY 4.0) or to the GitHub copy (ShareAlike would apply to released derived BDG2 files).
- **Evidence:** `docs/licences.md`.

### D12 — BDG2 is pinned to the Zenodo v1.0 release (CC BY 4.0) [data, P4]
- **Request or reason:** author's decision on the open point of D11 (2026-12-05): "use Zenodo v1.0 for BDG2".
- **Change:** the transfer study (NB6) uses `buds-lab/building-data-genome-project-2-v1.0.zip` from
  10.5281/zenodo.3887306 (595,266,464 bytes, MD5 `44393dc4cf61e84dec105e955368c890`, Zenodo API 2026-12-05). The
  fetcher is added to `tools/get_data.py` in NB6 and checks size and MD5.
- **Alternatives considered:** the GitHub copy (CC BY-SA LICENSE file); rejected by the author.
- **Evidence:** `docs/licences.md`.

### D13 — NB1 builds provenance from modules, with fixed definitions for the flags, figures and episodes [method, P4]
- **Request or reason:** author's request (2026-12-05): "start P4/NB1"; guide §5, §10, §16, §17.
- **Change:**
  1. The audit's mask logic moves to `src/provenance.py::mask_codes` (same rule as `src/audit/a05_imputation.py`;
     identical in every cell). Loading is in `src/heew_io.py`, with a parsed-array cache in `data/interim/` keyed by
     the archive's SHA-256.
  2. Flag Z (Eq. 3) is computed on the published values of all 152 series with L_Z = 24 h for all four metered
     variables; as the guide says, it is a flag only for Cooling and Heat. Tab 2 counts Z cells on the 147 building
     files (the audit's §3.4 counts all 152 files).
  3. Flag A uses Eq. 4 per aggregate (Total, CN01–CN04). Its yearly *deleted share* is
     Σ raw > 0 of the code-4 member cells / (Σ |published| of the members + that deleted sum).
  4. Flag W: `filled` = raw empty and published present; `impossible` = T, Td and RH all 0, or pressure 0.
  5. Fig 1 colours a building-day by the most severe family in it: D > S > Q (zero run on a code-0 cell) > M > P.
  6. Fig 2 uses one log axis for all panels; zero years are not drawn.
  7. Episode windows: **K1** = the run of hours with region Electricity φ > 0.5 that contains the longest run of
     hours where every building is raw-empty. **K2** = all other hours with φ > 0.5. **K4** = BN106, BN037 and
     BN082 Cooling, as in guide §10. **K6** = every −1 inside the active span of an Electricity column.
  8. All NB1 outputs go to `results/nb1_provenance/`. The catalogue is `results/nb1_provenance/episodes.csv`, not
     the `results/catalogue/episodes.csv` that guide §10 names. **[guide deviation, path only]**
- **Alternatives considered:**
  - For K1, the 14 h in which all 147 buildings are raw-empty. Rejected: the region series is 100 % synthetic for
    15 h (F15), and this window matches the audit's φ > 50 % list (19 h = K1 15 + K2 4).
  - For Fig 2, a linear axis. Rejected: CN04 Heat (100 %) squeezed every other line to the baseline.
- **Evidence:** `results/nb1_provenance/summary.json` (gate checks). **Code:** `tools/make_nb1_provenance.py`,
  `src/heew_io.py`, `src/provenance.py`.

### D14 — The HEEW cleaning (TCCA) is re-implemented as a module and used as the C-HEEW cleaner and cell labeller [method, P4]
- **Request or reason:** guide §10 K1 asks which fill offsets were used. Guide §11 needs the HEEW cleaner as a
  treatment that can be applied to injected gaps. The authors' scripts work on whole folders, so they cannot be
  applied to a single series.
- **Change:** `src/tcca.py::tcca_column` follows `energy_data_cleaning.py` (commit 3d8575f) step by step: codes
  ≤ −0.01 become NaN; an all-NaN column becomes −1; a leading NaN run becomes −1; θ = 5 · Q75 (numpy linear
  percentile over the non-NaN cells, the −1 cells included); cells > θ become NaN; NaN cells are filled in time order
  from the first ±1/24/168/720 h pair with both values present, the mean rounded to 3 decimals; otherwise one value
  is drawn from the column's non-NaN cells with pandas `Series.sample(1, random_state=77)`; a column that is
  all-close to 0 becomes −1. The aggregation script's final `round(3)` is `published_value()`. Each cell gets a label
  (kept, fill offset, random draw, or which −1 rule).
- **Alternatives considered:** calling the authors' scripts on one-column folders. Rejected: slower, and gives no
  per-cell label. The authors' scripts stay the reference (F01).
- **Evidence:** 0 differing cells against the published building values for all four variables (147 × 78,888 each;
  F12). **Code:** `src/tcca.py`; NB1 §2.

### D15 — Boundary-hour flag B: hours next to campus-wide gaps are kept but are not truth [guide deviation] [method, NB2]
- **Request or reason:** author's decision (2026-12-05), from F15 (the author called it "D14"; that number was
  already taken, so it is recorded as D15). The hours next to the K1 gap carry readings that the exact mask calls
  measured but that look partial: at 18:00 the valid sum fell from 22,178 to 5,353 kW, and 19 zeros were kept at
  09:00.
- **Change:**
  1. **Campus-wide gap hour.** At least 50 % of the active buildings are raw-missing in Electricity, where
     raw-missing means empty or a code ≤ −0.01.
  2. **Boundary hour B.** Any hour within ±1 h of a campus-wide gap hour that is not itself a gap hour.
  3. **At B hours,** every building cell (all metered variables) stays in the files with flag B and is excluded
     from the truth set. Eq. 2 becomes M = 1[m = 0] · (1 − Z) · (1 − B).
  4. **In V1 and V2,** the aggregates (CN01–CN04, Total) are set to missing at B hours.
  5. No attempt is made to identify individual partial readings.
  6. Guide §5 and §10 are corrected on K1: all 147 buildings are empty in 14 of the 15 h, not in all 15 (F15).
- **Implementation choice (not specified by the author; reported for review with the counts):** a building is
  *active* at hour t when t lies between its first and last valid raw Electricity reading (−0.01 < r < 10⁷).
  Missing cells inside that span count as missing. Buildings outside their span are not counted.
- **Guide changes:** §5 (row B, K1 example, truth rule), §6 (Eq. 2, new Eq. 3b), §10 (K1 row). §7 (the V1/V2
  aggregate rule) was not part of the request and is not yet edited; the aggregate rule is stated in §5 and here.
- **Alternatives considered:**
  - Identifying partial readings one by one (e.g. a drop rule). Rejected by the author; a drop check is reported
    for information only (NB2 §2).
  - Defining active buildings from published values (not −1). Not used, because it depends on the cleaning being
    studied.
- **Evidence:** F15; NB2 §1–2 (`results/nb2_versions/`). **Code:** `src/provenance.py::campus_gap_flags`.

### D16 — Filled cells are split by fill method for RQ2; H1 is restricted to interpolated fills and H1b is added [guide deviation] [analysis, NB5]
- **Request or reason:** author's decision (2026-12-05), from F13 (the author called it "D15"; renumbered because
  D-numbers are never reused). About 40 % of filled cells are random draws, not interpolations, and random draws
  are expected to behave differently.
- **Change:**
  1. E^fill is split into three groups with `results/nb1_provenance/fill_labels.npz`:
     - (a) interpolated from ±1 h (label 1);
     - (b) interpolated from ±24/168/720 h (labels 2–4);
     - (c) random draw (label 5).
  2. The matched ratio R (Eq. 9) is reported for each group and for all filled cells together.
  3. H1 (guide §2) now applies to interpolated fills (groups a and b): R < 1.
  4. New **H1b:** random-draw cells (group c) have R > 1. *Falsified if* the 95 % CI of R includes 1 or lies below
     it.
- **Alternatives considered:** keeping one E^fill set. Rejected: it would average two cell types with opposite
  expected effects.
- **Evidence:** F13 (`results/nb1_provenance/tcca_mechanisms.csv`). **Code:** to come in NB5.
