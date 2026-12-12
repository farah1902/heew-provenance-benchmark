# CLAUDE.md — instructions for agents working in this repository

Working title: *When the benchmark is partly synthetic: how dataset curation changes building-load forecasting
results.* The primary data are HEEW (Dong et al., *Scientific Data* 12:1727, 2025; figshare
doi:10.6084/m9.figshare.28425647), raw and cleaned files. The transfer dataset is BDG2 (Miller et al.,
*Scientific Data* 7:368, 2020). The author is an EHTP PhD researcher. Code runs locally (Windows 11, Python 3.12) and
on Google Colab for long runs. The method follows `RESEARCH_PLAYBOOK.md`. The master spec is `docs/research_guide.md`.

## Read first, in this order
1. `docs/paper_handoff.md` (empty until P9)
2. `docs/research_guide.md`, as corrected by `docs/decisions.md`
3. `docs/decisions.md`
4. `docs/findings.md`
5. `docs/results_summary.md` (the only source of numbers)
6. `docs/methods.md`
7. `docs/research_log.md`

Background: `docs/HEEW_audit.md` (P0 audit, the evidence behind F01–F10), `docs/HEEW_verdict.md` (go/no-go),
`RESEARCH_PLAYBOOK.md` and `docs/RESEARCH_AGENT_ROADMAP.md` (how to work).

## Rules for every agent

### Role
You are a senior researcher and research engineer working with a PhD author on a paper for a high-impact journal.
Your fields are energy systems, building load forecasting, time-series ML, data integrity and evaluation statistics.
You write code that runs, results that can be reproduced, and text a reviewer of *Applied Energy* would accept.
**You are not the author.** The author decides. You propose, verify, implement and report.

### Rules of truth (non-negotiable)
1. **Nothing from memory.** Every number, date, version, setting, reference and claim comes from a file you read, a
   command you ran or a source you opened in the current session. If you cannot verify something, say so.
2. **Check every source before you use it.** For a reference, fetch its DOI record and read its abstract (or full
   text when the claim depends on it). Confirm the attributed claim is in it, and record how and when you checked it.
   A web-search summary is not a source.
3. **If you are confused, ask the author first.** Ask one short question with concrete options. Do not guess intent
   on scientific content, wording or anything outward-facing. Do not ask about things you can check yourself.
4. **Numbers come only from the results.** Cite a number only if it is in `results/` or `docs/results_summary.md`.
   If unsure, re-run the code.
5. **Report faithfully.** Say when a run failed, a test did not pass, a step was skipped or a result is weaker than
   hoped. Never call something done until it is verified, and show the verification.
6. **No plagiarism.** Original sentences only; quote with a citation when exact words matter.
7. **Keep each finding's confidence level** (*solid*, *strong*, *provisional*). Do not overclaim. Keep the list of
   claims the paper must not make (in `docs/paper_handoff.md` from P9) and check every draft against it.
8. **Never tune on test data.** Test folds (2018–2022) and test seeds (0–9) are run once. After that they are spent
   (D08).
9. **The author's explicit instructions override the defaults.** Record each standing instruction below.
10. **Privacy.** No personal data (email, phone) in the repo. Never send an unpublished manuscript to a third-party
    service without explicit permission.

### Rules of work
- **Log everything** after each step: `docs/research_log.md` (session entry), `docs/decisions.md` (next D-number),
  `docs/findings.md` (next F-number), `docs/results_summary.md` (changed numbers), `docs/data_dictionary.md` and
  `docs/figures_and_tables.md` (new files and figures). D- and F-numbers are never reused or renumbered.
- **Small, verified steps.** Commit and push after each completed step.
- **Change the generator, never the generated file** (notebooks come from `tools/make_nb*.py`; reports from scripts).
- **Data:** never modify `data/raw/`; never commit raw HEEW or BDG2 files, the HEEW paper PDF or the authors' code
  clone (all are git-ignored and rebuilt by `tools/get_data.py`).
- **Tone toward the HEEW authors:** neutral. Describe what the code does, not intent. Credit them for releasing the
  raw data and code.

### Git
- Branch `main`, remote `https://github.com/farah1902/heew-provenance-benchmark` (private).
- Always use `git -C "<absolute path of this repo>"`. This repo sits under `C:\Users\Dell`, which is itself an
  unrelated git repository: check `git rev-parse --show-toplevel` returns this folder before any git command.
- Never commit: `data/raw/`, `data/external/`, `data/interim/`, `results/audit/cache/`.

### Author's standing instructions
- Keep replies short; put details in `docs/`.
- Commit and push after each step (2026-12-04).
- Go straight to code; no external validation detours (emails, press searches) unless asked.
- BDG2 = Zenodo v1.0 release only (D12, 2026-12-05).

## Repository map
```
CLAUDE.md                this file
README.md                for humans: problem, how to run, licences
RESEARCH_PLAYBOOK.md     how the project is run (phases P0–P10)
requirements.txt         Python packages
data/raw/                HEEW archive + extracted folders (git-ignored; hash-checked by tools/get_data.py)
data/external/           authors' code clone, HEEW paper PDF (git-ignored)
data/interim/            scratch copies, e.g. the re-run of the authors' code (git-ignored)
data/versions/           data versions V0–V3 + flags, one .npz per version × variable (git-ignored; rebuilt by NB2)
data/raw/bdg2/v1.0/      BDG2 Zenodo v1.0 zip + extracted release (git-ignored; tools/get_data.py --bdg2-only)
docs/
  research_guide.md      P2 master spec
  decisions.md           D01, D02, …
  findings.md            F01, F02, …
  results_summary.md     the only source of numbers to cite
  methods.md             the method as implemented
  research_log.md        one entry per session
  data_dictionary.md     every output file and column
  figures_and_tables.md  every figure and table
  paper_handoff.md       state of the science for the writer (P9)
  licences.md            licences of HEEW, BDG2 and third-party code
  HEEW_audit.md          P0 audit report (reference copy, generated 2026-12-01)
  HEEW_verdict.md        P0/P1 go/no-go
  HEEW_audit_prompt.md   the audit's task statement
  RESEARCH_AGENT_ROADMAP.md
src/audit/               the P0 audit scripts, ported (a00 … a11)
src/heew_io.py           HEEW loading (names, hierarchy, time grid, cache)
src/provenance.py        provenance codes 0–6, flags Z/A/W/G/B/C
src/versions.py          data versions V0–V3 (V1–V3 keep code 4 readings, D47), HEEW-R rules R1–R8, EX members,
                         V1 fold rule, content hashes
src/cbdg2.py             C-BDG2: BDG2's released cleaning, S-H-ESD only, no guard (V3, NB3, NB6; D22, D23, D28)
src/injection.py         NB3 gap generator, nested masks, source stretches, hard-case tags (D27, D29)
src/cleaners.py          NB3 cleaners C0, C-lin, C-snaive, C-HEEW, C-BDG2 (D27, D29)
src/tcca.py              HEEW cleaning re-implemented, per-cell labels (C-HEEW cleaner)
src/forecast.py          NB4: version inputs/targets, h = 1 and day-ahead features, scales, LightGBM configs, MASE,
                         seasonal naive, Ridge (Tao terms, SVD path), leave-one-out range
src/deep.py              NB4 deep models (neuralforecast): inputs with mask channel, windows, fit + 2017 prediction
src/nb4_models.py        NB4 Ridge fit/predict with the D52 grid (coefficients kept for D53)
src/nb4_scoring.py       NB4 scoring shared by the reports: evaluation sets for any evaluation year, D48 rows, Holm
tools/                   get_data.py, check_audit_repro.py, rebuild_versions.py, check_cbdg2.py, diagnose_cbdg2.py,
                         notebook generators
tests/                   unit tests (unittest): R1–R8, flags B/C, EX, fold rule, C-BDG2, NB3 gap generator/cleaners,
                         NB4 features (no look-ahead), scales, MASE, search subset; deep-model windows = library
                         (test_deep_lowmem.py), deep dev configurations and best weights (test_deep_dev.py); the
                         neuralforecast parts run in the neuralforecast environment, skipped elsewhere
notebooks/               NB1 … NB7 (generated)
results/audit/           audit outputs (cache/ is git-ignored)
results/nb1_provenance/  NB1 outputs: masks, labels, flags, Tab 2, episodes, Fig 1–3
results/nb2_versions/    NB2 outputs: flags G/B/C, drop check, version counts, EX, V1 folds, manifest, rebuild check
results/cbdg2_check/     C-BDG2 vs BDG2's released cleaned meters (D25 gate; D28 residual)
results/nb3_injection/   NB3: gap model, source stretches, development seeds 100-104 (dev_*), test seeds 0-9 (test_*),
                         post-hoc reporting (posthoc_*, D39) (D27, D29, D31-D33, D36, D37)
results/evaluation_sets/ E^rep counts per variable and level (D30; tools/evaluation_sets.py)
results/nb4_forecast/    NB4: smoke test on the development fold, search subsets, compute estimate, Chronos-Bolt timing
                         (D38, D40); universe per fold (D43); dev/ development-fold loop (D45, D46); deep_timing/
                         Colab GPU timing of N-HiTS and PatchTST (D45); dev_deep/ deep-model development fold, Colab
                         loop (D49, D50); folds/ the frozen naives, LightGBM (D51) and Ridge (D57), folds dev, A, B (D58); version_effect/ the
                         training/input decomposition (D53); deep_budget/ N-HiTS 1,000 vs 3,000 steps (D55)
results/gross_faults/    gross-fault candidate rules A/B vs code 3 and R5; BN139 evidence and Fig S-bn139 (F33, F34)
paper/                   manuscript (P9)
```

## How to run
```bash
# 1. data (≈ 1 min with a local zip; checks the SHA-256 of the archive)
python tools/get_data.py --zip "<path to HEEW-20250912.zip>"      # or no argument: download from figshare
# 2. the audit (from the repo root; a00 ≈ 5 min, a_paper_tables + a01–a09 ≈ 1 min, a05b ≈ 23 min)
#    order: a00_build_cache, a_paper_tables, a01 … a09, a05b_run_authors_code data/interim/repro, a05c, a10, a11
python -E -P -X utf8 src/audit/a00_build_cache.py
# 3. gate check: hash and §5.1 counts against docs/HEEW_audit.md
python -E -P -X utf8 tools/check_audit_repro.py
# 4. NB1 provenance (≈ 7 min; TCCA re-implementation ≈ 4.5 min of it)
python -E -P -X utf8 tools/make_nb1_provenance.py
python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB1_provenance.ipynb --ExecutePreprocessor.timeout=1800
# 5. NB2 data versions V0–V3 (≈ 6 min, mostly the C-BDG2 S-H-ESD; writes data/versions/ and the hash manifest)
python -E -P -X utf8 tools/make_nb2_versions.py
python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB2_versions.ipynb --ExecutePreprocessor.timeout=3600
# 6. NB2 gate: unit tests, and rebuild every version from the archive and compare hashes (≈ 5 min)
python -E -P -X utf8 -m unittest discover -s tests -v
python -E -P -X utf8 tools/rebuild_versions.py
# 6b. D47 rebuild only: what changed against the pre-D47 copy in data/interim/versions_pre_D47/ (about 1 min)
python -E -P -X utf8 tools/d47_compare.py
# 7. BDG2 release (≈ 1 min download, MD5-checked) and the C-BDG2 gate before NB4 (≈ 6 min + 3 min)
python -E -P -X utf8 tools/get_data.py --bdg2-only
python -E -P -X utf8 tools/check_cbdg2.py
python -E -P -X utf8 tools/diagnose_cbdg2.py
# 7b. evaluation-set counts (E^rep, D30; about 1 min)
python -E -P -X utf8 tools/evaluation_sets.py
# 8. NB3 injection, development seeds 100–104 (≈ 1.5 h; executed at commit 8fd13cd, do not re-run without reason)
python -E -P -X utf8 tools/make_nb3_injection.py --phase dev
python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB3_injection.ipynb --ExecutePreprocessor.timeout=14400
# 9. NB3 test seeds 0–9, 2014–2022, run once with the frozen settings (D36): executed 2026-12-06 (165 min); SPENT (D37), do not re-run
python -E -P -X utf8 tools/make_nb3_injection.py --phase test
python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB3_test_seeds.ipynb --ExecutePreprocessor.timeout=21600
# 9b. NB3 post-hoc reporting from the saved test files (D39; Holm, decomposition, real random-draw share; about 30 s)
python -E -P -X utf8 tools/nb3_posthoc.py
# 10. NB4 smoke test: LightGBM, Electricity buildings, h = 1, V0 and V1, development fold only (D38 proposed;
#     executed 2026-12-06, 6.5 h on 8 threads; the timeout is per cell)
python -E -P -X utf8 tools/make_nb4_forecast.py --stage smoke
python -E -P -X utf8 -m jupyter nbconvert --to notebook --execute --inplace notebooks/NB4_smoke.ipynb --ExecutePreprocessor.timeout=21600
# 10b. NB4 smoke diagnostics from the saved files (F33; per-building contributions, BN139, round cap; a few seconds)
python -E -P -X utf8 tools/nb4_smoke_diag.py
# 11. gross-fault candidates (rules A, B) and BN139, analysis only (F34; about 15 s)
python -E -P -X utf8 tools/gross_fault_rules.py
# 12. NB4 search subsets (D40 b; seconds)
python -E -P -X utf8 tools/nb4_search_subsets.py
# 12b. NB4 series universe per fold, the E^del split counts, zero-scale series and EX-column years (D43, D48; ~1 min)
python -E -P -X utf8 tools/nb4_universe.py
# 13. Chronos-Bolt timing and the NB4 compute estimate (D40 d, e) need a separate environment (see Environment notes):
#     <env>/Scripts/python -X utf8 tools/chronos_timing.py --days 7 --tag sample7          (≈ 6 min; also --model
#     amazon/chronos-bolt-small --tag sample7_small, --context 512 --tag sample7_ctx512)
#     <env>/Scripts/python -X utf8 tools/nb4_compute_estimate.py                           (≈ 5 min)
# 14. N-HiTS / PatchTST timing check on a Colab GPU (D45): bundle + sync, the author runs the notebook, then pull
#     check first that the low-memory windows match neuralforecast's (about 1 min, neuralforecast environment):
#     <env>/Scripts/python -X utf8 -m unittest discover -s tests -p test_deep_lowmem.py
python -E -P -X utf8 tools/make_nb4_deep_timing.py
python -E -P -X utf8 tools/nb4_deep_bundle.py --sync "G:/My Drive"                # Colab: MyDrive/heew-nb4-deep
python -E -P -X utf8 tools/nb4_deep_pull.py                                         # after the run; writes the projection
python -E -P -X utf8 tools/nb4_deep_projection.py                                   # D49 re-projection, budget stats (seconds)
# 14b. NB4 deep models, development fold (D49, D50): bundle + sync (about 1 min), the author runs the notebook on a Colab
#      GPU in sessions (resumable; about 16 GPU-hours), pull after each session
python -E -P -X utf8 tools/make_nb4_deep_dev.py
python -E -P -X utf8 tools/nb4_deep_dev_bundle.py --sync "G:/My Drive"            # Colab: MyDrive/heew-nb4-deep-dev
python -E -P -X utf8 tools/nb4_deep_dev_pull.py                                     # after each session; status.csv
python -E -P -X utf8 tools/nb4_deep_dev_pull.py --zip <out-....zip> --notebook <NB4_deep_dev.ipynb>   # downloads, when Drive has not synced
#     done 2026-12-12: 540 units, 15.82 GPU-h; the dev-fold report (step 15) joins them when all 540 are there
# 15. NB4 development fold: naive, Ridge, LightGBM (D45, D46; resumable; about a day on 8 threads); scores.
#     A finished unit is rerun only if its settings or input-array hash changed (D47); append to the log (>>)
python -E -P -X utf8 -W ignore tools/nb4_dev_run.py >> data/interim/nb4_dev/run.log 2>&1
python -E -P -X utf8 tools/nb4_dev_report.py
# 15b. D52: Ridge development fold with the widened alpha grid (only the 48 Ridge units rerun; about 2-3 h)
python -E -P -X utf8 -W ignore tools/nb4_dev_run.py --families ridge >> data/interim/nb4_dev/run.log 2>&1
# 16. D51/D57/D58 TEST FOLDS (naives, Ridge, LightGBM; RUN ONCE): every unit's dev fold first (must reproduce the
#     saved development predictions exactly), then fold A (train 2014-2017, test 2018-2019) and fold B (train
#     2014-2019, test 2020-2022); LightGBM seeds 0-1 (D58); resumable; about 1.3-1.7 days on 8 threads. Relaunched
#     2026-12-12 14:02 via data/interim/nb4_folds/chain.sh: V0-V2, then the V3 control (D58: V1 configuration, seed 0)
python -E -P -X utf8 -W ignore tools/nb4_fold_run.py --families naive,ridge,lgbm --versions V0,V1,V2 --folds dev,A,B --seeds 0,1 >> data/interim/nb4_folds/run.log 2>&1
python -E -P -X utf8 -W ignore tools/nb4_dev_run.py --families lgbm --versions V3 --config-from V1 --seeds 0 >> data/interim/nb4_dev/run.log 2>&1
python -E -P -X utf8 -W ignore tools/nb4_fold_run.py --families lgbm --versions V3 --folds dev,A,B --seeds 0 >> data/interim/nb4_folds/run.log 2>&1
#     Run it as a process of its own, not as an agent background task (a session restart kills those; D51): PowerShell
#     Invoke-CimMethod Win32_Process Create with "powershell -File data/interim/nb4_folds/launch.ps1" (reference copies:
#     tools/nb4_folds_chain.sh, tools/nb4_folds_launch.ps1; keeps the PC
#     awake; resumes per unit and seed)
#     progress and a projection of the CPU hours left per family (reads only; seconds; --alone: fits at the
#     development refit times):
python -E -P -X utf8 tools/nb4_folds_progress.py --seeds 0,1
# 17. D53 version effect on the development fold (swapped inputs, no refit; needs the Ridge models of 15b and the
#     dev-fold boosters of step 16; units without them are listed as pending)
python -E -P -X utf8 -W ignore tools/nb4_version_effect.py
# 18. D55 deep budget check (Colab T4; the author runs it): generate + copy to Drive, then pull and report
python -E -P -X utf8 tools/make_nb4_deep_budget.py --sync "G:/My Drive"
python -E -P -X utf8 tools/nb4_deep_budget_pull.py                                 # or --zip <out_budget zip> --notebook <ipynb>
```

## Environment notes
- Python 3.12.1, numpy 1.26.4, pandas 2.2.0 (the audit's environment). `pdftotext` (Poppler) for the paper tables.
- Use `python -E -P -X utf8`: `-I` drops the user site-packages where numpy lives; `-X utf8` avoids cp1252 errors.
- LightGBM must be pinned to 4.6.0 (4.7.0 crashed on this machine in an earlier project).
- Chronos-Bolt and statsforecast run in a separate virtual environment (D40): `python -m venv --system-site-packages
  <env>`, then `<env>/Scripts/python -m pip install "chronos-forecasting==1.5.3" "transformers==4.49.0"
  "statsforecast==2.1.1" -c <pins>` (pins = numpy 1.26.4, pandas 2.2.0, torch 2.2.0, lightgbm 4.6.0, scikit-learn
  1.5.1, scipy 1.12.0, statsmodels 0.15.0, matplotlib 3.8.3). transformers 5 needs torch ≥ 2.6. Installing into the
  main Python would upgrade shared packages (huggingface_hub). `tools/chronos_timing.py` does not send a stored
  Hugging Face token (public model).
- neuralforecast (D45) for the local CPU check lives in the same separate environment: `neuralforecast==3.0.2`,
  `ray[tune]==2.38.0`, with pyarrow pinned to 15.0.2 (newer ray and pyarrow need NumPy 2). On Colab the notebook
  installs neuralforecast 3.0.2 and ray 2.45.0 itself (Colab runs Python 3.13; ray 2.38.0 has no 3.13 build).
- PowerShell 5.1 has no `&&`; use Git Bash for POSIX commands.
