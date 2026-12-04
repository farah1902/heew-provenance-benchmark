# RESEARCH_PLAYBOOK.md — how to build a Q1 paper from a public dataset with Claude Code

This file tells a Claude Code session how to take a public dataset to a submitted Q1 journal paper, following
the method used for *Grid event or data artefact? Hierarchical weak supervision for anomaly attribution in
multi-city feeder telemetry* (UCI dataset 1158, Morocco smart meters, 2026). That project is the worked example
throughout; replace its specifics with your own.

Put this file at the root of the new repository and tell the session: **"Read RESEARCH_PLAYBOOK.md and follow it."**

---

## 0. The ten rules (read these even if you read nothing else)

1. **Evidence before framing.** Look at the raw data before choosing the topic. The best paper ideas came from
   anomalies seen in the data (simultaneous zeros across cities, held values, straight-line fills), not from
   the literature.
2. **One source of truth for numbers.** Every number in the paper comes from `results/` or
   `docs/results_summary.md`. Never type a number from memory. If unsure, re-run the code.
3. **Log every decision and finding.** Decisions get D-numbers (`docs/decisions.md`), findings get F-numbers
   (`docs/findings.md`). Another agent must be able to write the paper from the docs alone.
4. **Separate development from test.** Tune on development seeds or periods. Run the test once. After that the
   test is spent: no design change may be based on it (record this as a decision).
5. **Report what goes against you.** Losses to simple baselines, null ablations and falsified hypotheses go in
   the paper. Reviewers find them anyway; disclosed, they become strengths.
6. **The benchmark must not be built to favour the method.** If it is (for example, injected events copy the
   rules' own signatures), say so in the design and the limitations.
7. **Verify every reference from its DOI record** (Crossref or publisher) and check each cited claim against the
   paper itself. Never cite from memory.
8. **Strong baselines.** At least one classical method practitioners use, one deep method close to yours, and
   the standard tool of your sub-field (here: Snorkel's label model). Weak baselines get papers rejected.
9. **Small, reviewable steps.** One notebook or one paper section at a time, committed and pushed, then reviewed.
10. **Respect the user's time.** Short replies, full working code, results pushed to the repo.

---

## 1. Phases at a glance

| Phase | Goal | Main deliverable | Gate before the next phase |
|---|---|---|---|
| P0 | Understand the data | Data audit + inventory table | Every quirk counted and reproducible |
| P1 | Choose the problem | 5 candidate topics, 1 chosen with reasons | Topic fits the data's real evidence; not done by the dataset's own papers |
| P2 | Write the research guide | `docs/research_guide.md` (master spec) | Equations, rules, metrics, roadmap complete |
| P3 | Set up the repository | Layout, `CLAUDE.md`, docs skeleton | Rule engine v0 reproduces the audit numbers |
| P4 | Evidence figures | NB1 | Every key real event plotted |
| P5 | Build the method | NB1b, NB2, NB3 | Method runs end to end on real data |
| P6 | Benchmark | NB4 (+ deep baselines, ablations) | Test run done once; results in `results_summary.md` |
| P7 | Downstream + transfer | NB5, NB6 | Practical impact and generalisation measured |
| P8 | Final set | NB7: catalogue, figures, tables, MANIFEST | Every paper number traceable to a file |
| P9 | Write the paper | `paper/` (LaTeX), handoff doc, outline | Each section reviewed and accepted |
| P10 | Review + submit | Robustness checks, submission package | Journal rules, declarations, public code repo |

---

## 2. P0 — Understand the data

**Do:**
- Read the dataset page and every paper the dataset authors published on it (data paper and application paper).
  Record which claims each one supports, with page or table numbers.
- Load every file and sheet. Record per series: start, end, step, unit, rows, missing steps, duplicated stamps,
  backward jumps, exact zeros, runs of identical values, runs of collinear values.
- Compute a SHA-256 hash and byte size of the analysed file, and the download date. These go in the paper.
- Look for **cross-series simultaneity**: do anomalies start at the same timestamp in several series? It often
  reveals the acquisition chain (shared logger, shared export, shared merge step).
- Check timestamps against **every relevant clock calendar** (here: European DST and Moroccan Ramadan changes).
  A profile-alignment test (Eq. 9 below) shows whether the recorded clock shifted.
- Compare the official metadata with what you find (here the repository said "no missing values"; there were
  12 missing stamps per southern city). Contradictions make strong motivating sentences.

**Output:** an inventory table (series × start, end, step, unit, rows, zeros) and a quirk table (quirk, where,
count, evidence). Both go into the guide, then into the paper's Data section.

---

## 3. P1 — Choose the problem

1. Write 5 candidate Q1 topics, each with: hook (a fact from the data), paper idea, target journals.
2. Search what has already been published on the dataset. Avoid the topic its own papers cover (here: load
   forecasting), unless you do something clearly different.
3. Check each topic against the data's **level of aggregation**. Example: electricity-theft detection was
   dropped because the data are feeder aggregates; theft happens at customer meters and has no labels.
4. Prefer topics where the data itself provides the evidence and where the method can be validated without
   external labels.
5. Record the choice and the rejected alternatives in the memory/decision log.

**Core idea template:** "Each <anomaly type> leaves a different signature at a different level of the
<physical hierarchy>, so the hierarchy can label the data without manual annotation."

---

## 4. P2 — The research guide (master spec)

Write `docs/research_guide.md` with these sections, in this order. It is the spec every later phase follows.

1. **Summary:** pitch, core idea, numbered contributions, working title.
2. **Problem and research questions:** problem statement, RQ1–RQ5, hypotheses H1–H3 (each testable in the data).
3. **Data inventory and verified quirks** (from P0).
4. **Corrections to any earlier plan:** table "plan item | problem found | fix". Keep extending this table later.
5. **Typology:** table "code | type | hierarchy level | measurable signature | observed example". Separate the
   classes by family (here A = acquisition artefacts, imputed; G = grid events, kept; N = no typed class fits).
6. **Notation and preprocessing equations** (Section 6 below).
7. **Labelling rules:** table "rule | votes | condition | default parameters", plus 2–3 rules in formal notation.
   Mark which rules are *defining* (stronger prior) and which use external evidence (keep those out of the
   data-only evaluation).
8. **Label model and end model** (equations).
9. **Detector:** predictor, multi-scale decomposition, residual hierarchy, scores, fusion.
10. **Architecture diagram** (two branches: sparse typed evidence + dense untyped evidence, meeting at an end model).
11. **Synthetic injection protocol:** one row per type, signatures copied from real episodes, contamination rates
    near the observed rate (here 1/3/7%), 10 seeds, hard negatives (holidays, Ramadan, weekends).
12. **Metrics** (Section 7 below).
13. **Downstream evaluation:** cleaning strategies S0 raw, S1 naive, S2 typed, S3 oracle (+ controls).
14. **Event catalogue:** the large real events with signature, provisional type, confidence, what to validate.
15. **Baselines, ablations, generalisation.**
16. **Figures and tables plan for the paper.**
17. **Roadmap** with one gate per phase.
18. **Risks and threats to validity** (circularity, few real events, thresholds tuned by eye, time zones, "just
    data cleaning" objection).
19. **References and sources.**

---

## 5. P3 — Repository layout and working files

```
data/raw/                 input data, never modified (hash recorded)
docs/
  research_guide.md       P2 master spec (later corrected via decisions.md)
  decisions.md            D01, D02, … : decision, alternatives, why, evidence, code location; mark [guide deviation]
  findings.md             F01, F02, … : finding, numbers, evidence files, implication, confidence (solid/strong/provisional)
  results_summary.md      the only source of numbers to cite, by section
  methods.md              the method exactly as implemented, paper-ready
  research_log.md         chronological log of every session
  data_dictionary.md      every output file and column
  figures_and_tables.md   every figure: source code, data file, paper role
  paper_handoff.md        state of the science for the writer (see P9)
  transfer_protocol.md    for a second dataset: each component frozen / re-estimated / adapted
src/                      importable modules (rules, label model, detector, injection, benchmark, downstream, paper figures/tables)
notebooks/                NB0…NB7, generated by tools/make_nb*.py, executed with nbconvert
tools/                    one-off analyses and generators; each writes to its own results/ subfolder
results/                  one subfolder per stage; summary.json in each with versions, backend, seeds
paper/                    LaTeX manuscript, OUTLINE.md, README.md (status table), tools/, supplementary/
CLAUDE.md                 instructions for agents: read order, repo map, rules, how to run, conventions
```

**Templates for the logs:**

```markdown
### D17 — Hold threshold at 30-min resolution [guide deviation]
- **Decision:** a hold needs ≥ 12 identical values at 30 min (≥ 6 at 10 min).
- **Alternative rejected:** 6 at both resolutions.
- **Why:** whole-kW values repeat by chance: Marrakech zone 2 has 125 runs ≥ 6 but only 8 runs ≥ 12.
- **Code:** `src/rules_v1.py::hold_mask`.

### F16 — The only regional-outage candidate is an artefact (strong)
- **Finding:** on 16 Jul 2023 every Laâyoune zone is a straight-line fill while B and F read exact zeros.
- **Numbers:** … **Evidence:** `results/catalogue_v1/items.csv` rows …
- **Implication for the paper:** no G1 event in the real data; §6.1.
```

**Notebook pattern:** write a generator `tools/make_nbX_name.py` that builds the `.ipynb` (cells as strings),
then execute with `python -m jupyter nbconvert --to notebook --execute --inplace`. Edit the generator, not the
notebook. Long runs (GPU, hours) go to Colab with a resumable loop over (rate, seed) that skips finished runs.

**Commit after each completed step** and push. Never commit data you may not redistribute, secrets or personal
contact details.

---

## 6. Equation patterns (adapt the symbols to your data)

Write every equation as LaTeX in the guide, number it, and keep the numbering in the paper in order of reference.

**Expected value and relative level** (removes time-of-day effects and makes units comparable):
```latex
\hat{x}_t^{z} = \operatorname{median}\{ x_{t-kP}^{z} : k=1,\dots,K,\; x_{t-kP}^{z} > 0 \}, \qquad \rho_t^{z} = x_t^{z} / \hat{x}_t^{z}
```
State the warm-up (first K days) and the minimum number of valid values.

**State indicators** (one per signature): dead `x = 0 ∨ ρ ≤ ε`; hold `x_t = x_{t-1} ≠ 0` for ≥ m steps;
straight line `|Δ²x| < tol, Δx ≠ 0` for ≥ m steps; exact-zero share `η_E`. Give their precedence.

**Hierarchy features:** simultaneity `S_E` (number of systems/cities whose runs start within τ),
restoration ratio `r_E` and overshoot `π_E` against `x̂`, conservation index
`κ = |Σ_z Δ_z| / max_z |Δ_z|`, clock offset `δ* = argmax_δ corr(p_pre, shift_δ(p_post))`.

**Label model** (Dawid–Skene; constrain it when rules are sparse and single-label):
```latex
q_i(y) \propto \pi_y \prod_{r:\,\lambda_r(i)\neq\varnothing} \theta_r\big(y,\lambda_r(i)\big)
```
Lesson learned: ignoring abstentions makes single-label rules uninformative (posterior = prior); a free confusion
matrix is unstable across restarts. A one-coin model with feasible sets per item kind and priors on defining
rules was fully stable. Say "well-posed and stable", not "identifiable", unless you prove it.

**End model** (noise-aware loss on soft labels): `L = −(1/n) Σ_i Σ_y q_i(y) log f_φ(y | φ_i)`.

**Residual hierarchy** (maps residuals to typology levels):
```latex
g_t = \operatorname{med}_{z\in R} e_t^{z}, \quad u_t^{c} = \operatorname{med}_{z\in Z_c} e_t^{z} - g_t, \quad v_t^{c,z} = e_t^{z} - g_t - u_t^{c}
```
Robust z-score per level; event formation by smoothing window, quantile threshold and gap merge (tuned per
detector on development seeds, every detector alike).

**Fusion** (product of experts, so either source can change the winning type):
`p(y | E) ∝ q_E(y)^β f(y | φ_E)^{1−β}`; state the β used on real data and its sensitivity.

---

## 7. Metrics menu

| Question | Metric | Notes |
|---|---|---|
| Found? | Event-wise P/R/F1 (overlap ≥ 1 step) | Avoid point-adjusted F1 as headline (inflates; Kim et al., AAAI 2022) |
| Ranking? | AUC-PR, VUS-PR | VUS is robust to boundary lag (Paparrizos et al., PVLDB 2022) |
| Boundaries? | Median start/end error (min) | |
| Right type? | Macro-F1, per-class F1, confusion matrix | Headline for attribution |
| Honest probabilities? | ECE, Brier, NLL, per class | Report per class: averages hide overconfident classes |
| Rules healthy? | Coverage, overlap, conflict, learned precision | Weak-supervision diagnostics |
| Practical impact | Outage hours vs truth (ratio), MASE, RMSE, sMAPE | Never MAPE near zero |
| Significance | Paired Wilcoxon over seeds; Diebold–Mariano (HAC) | Add block/episode bootstrap as robustness |

Report mean ± s.d. over seeds. Smallest attainable Wilcoxon p: 2/2¹⁰ = 0.002 with 10 seeds.

---

## 8. P4–P8 — Notebooks (worked example)

| NB | Content | Typical outputs |
|---|---|---|
| NB0/v0 | Data audit, rule engine v0 | timestamp audit, zero events, stuck runs, transfers (CSV) |
| NB1 | Evidence figures of the real key events | stacked-zone plots with state shading |
| NB1b | Rule engine v1: items, all rules, votes, episodes | items.csv, votes.csv, rule summary |
| NB2 | Label model: fit, restarts, recovery test, sensitivity | q.csv, stability table |
| NB3 | Detector + end model + fusion on real data | scores, detector-only candidates, p_type.csv |
| NB4 | Injection benchmark: dev selection, test seeds, baselines, ablations | Tables (detection, attribution, ablation), Wilcoxon |
| NB5 | Downstream: cleaning strategies, forecasting, outage statistics, controls | MASE/DM tables, outage ratios |
| NB6 | Transfer to a second dataset with the method frozen | transfer table, protocol diagram |
| NB7 | Final catalogue, figures, tables, MANIFEST.md | paper set, released catalogue |

**Benchmark discipline:** development seeds (here 100–104) for selection; test seeds (0–9) once; then record
"test seeds spent". Post-hoc analyses are allowed only if they change no design choice; label them as such.

**Controls a reviewer will ask for:** a strategy that isolates each ingredient (here S1b: the typed imputer
applied to every flagged run with no event indicator, which showed the forecast gain comes from the imputer
and that typing matters for outage statistics).

---

## 9. P9 — Writing the paper

**Before writing,** produce `docs/paper_handoff.md`: the paper in one paragraph; storyline; corrections table;
contributions with status; RQ/H with evidence; threats to validity; **claims the paper must NOT make**; what is
missing; writing conventions; where things are. Then `paper/OUTLINE.md`: the value thread (V1–V5, each claim
with its evidence and section), journal rules, word budget per section, place of every figure/table/equation.

**Framing rule:** lead with what the data actually contain and the practical impact; present learned
components as what they really are (here: rules carry detection; the detector extends coverage; the learned
graph adds no skill and is reported as an ablation, never in the title or abstract).

**Structure and budget used (8,000-word body, Elsevier `elsarticle`):**

| Section | Words | Content |
|---|---|---|
| 1 Introduction | ~690 | problem, hook (the striking data facts), gap, RQs + hypotheses as one paragraph, contributions, roadmap |
| 2 Related work | ~890 | closest literatures (incl. "bad data vs event" in power systems), weak supervision, positioning table; ONE novelty claim |
| 3 Data, hierarchy, typology | ~890 | inventory, file version + hash, quirks, hierarchy, problem formulation (all item kinds), typology table |
| 4 Method | ~1,730 | preprocessing, states, items, rules table, label model, detector, end model, fusion, cleaning |
| 5 Experimental design | ~880 | injection, splits, baselines, metrics, statistics, transfer, AI-assisted code statement |
| 6 Results | ~1,940 | real data first, then attribution, detection, calibration, downstream, transfer |
| 7 Discussion | ~860 | answers table (RQ/H), prior work, implications, limitations |
| 8 Conclusions | ~210 | findings, impact, extensions |

Plus: abstract ≤ 250 words, 3–5 highlights ≤ 85 characters, 1–7 keywords, graphical abstract (≥ 1328 px wide,
readable at 13 cm), supplementary PDF, declarations (data/code availability with URL and hash, CRediT,
competing interests, funding, **generative-AI declaration above the references**).

**Writing order:** 3 → 4 → 5 → 6 → 7 → 2 → 1 → 8 → abstract → highlights → graphical abstract → cover letter.

**Paper tools** (`paper/tools/`): `wordcount.py` (texcount; captions, tables, maths excluded), `check_tables.py`
(recompute every printed cell from unrounded files: avoids double rounding), `export_figures.py` (no titles
baked into images, TrueType fonts, print width), `make_highlights.py`, `make_graphical_abstract.py`,
`make_supplementary.py`, `make_cover_letter.py`.

---

## 10. Section review checklist (use after every section)

Reply to the author in **short** form: verdict (accepted / minor / major), then numbered fixes.

- Every number matches `results/` (recompute sums, ratios, rounding).
- Terms identical across sections, figures and captions (one name per concept).
- Definitions cover every item kind and every class (including "N = no typed class fits", not "normal").
- Hypotheses are not stated as facts before the evidence section.
- Every parameter needed to reproduce is stated (kernel size, thresholds, β, warm-up, offline vs online).
- Claims are not stronger than the evidence ("not found" rather than "does not exist"; "by our typing").
- Unsupported adjectives removed ("adds interpretability" without evidence).
- Non-significant results are not used as the lead.
- Benchmark bias and calibration failures under transfer are stated.
- Baselines: classical + deep + the sub-field's standard tool; untuned-hyperparameter caveat stated.
- Related work: the closest literature is present; novelty is one claim, not four conjuncts.
- Prior studies on the same dataset are discussed neutrally.
- Word count checked (bug seen: a naive LaTeX comment stripper deletes text after every `\%`).

---

## 11. P10 — External review and submission

**Triage an external review** (human or AI tool) into: wrong (show why with stored results), real defects
(fix), cheap analyses from stored results (do), one worthwhile control experiment (run), wording points (pay for
each added sentence with a cut), already disclosed, decline (too costly or would change design on spent test
seeds). An AI review score is not a prediction of the journal's decision.

**Submission checklist:**
- [ ] Body within the journal's limit (check whether tables count; recount after the last edit).
- [ ] Abstract, keywords, highlights within limits; highlights in a separate editable file named "highlights".
- [ ] Graphical abstract readable at its display size; colour encodes meaning consistently.
- [ ] Figures as separate files, no baked-in titles, embedded fonts, ≥ 300 dpi.
- [ ] Generative-AI declaration present (writing) and AI-assisted code stated in Methods.
- [ ] Data availability: public repository URL reachable anonymously, licences (code MIT, data/results CC BY),
      third-party data credited, file hash; Zenodo DOI if possible.
- [ ] No phone numbers or private data in the manuscript or public repo.
- [ ] Cover letter: problem, method, 3–4 headline numbers, why this journal, data/code, standard declarations.
- [ ] **Journal cost model checked:** hybrid journals let you publish free via the subscription route; fully
      open-access journals charge an APC (here IJEPES and Energy and AI were excluded for this reason).
- [ ] If rejected: adapt the framing and cover letter to the new journal's audience; withdraw any other
      pending submission before stating "not under consideration elsewhere".

---

## 12. Known pitfalls

- LightGBM 4.7.0 crashed on Windows; 4.6.0 pinned. Record backend and versions in every `summary.json`.
- Colab + Drive: sync by hash before a run, pull only that notebook's outputs after; flush and save.
- Timestamps may follow two clock calendars at once; never "correct" them silently.
- Figures exported for exploration often carry titles inside the image; journals want captions in LaTeX only.
- A private repository linked in the paper is unreachable for editors; test the URL logged out.

---

## 13. Kick-off prompt for a new session

> Read `RESEARCH_PLAYBOOK.md`. The dataset is <name, URL>. Start with P0: download it into `data/raw/`, record
> its hash, audit every series, and give me the inventory and quirk tables. Then propose five Q1 topics (P1)
> with one recommended. Keep replies short; put details in `docs/`; commit and push after each step.
