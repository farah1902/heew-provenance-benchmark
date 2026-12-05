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
