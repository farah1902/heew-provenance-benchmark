# End-to-end roadmap for a research agent: from the first plan to the final `main.tex`

This guide was distilled from one complete project: *Grid event or data artefact? Hierarchical weak supervision for
anomaly attribution in multi-city feeder telemetry* (EHTP PhD, November 2026). That project produced:

- one private repository with 7 executed notebooks;
- 109 recorded decisions (D01–D109) and 66 findings (F01–F66);
- a 45-page Applied Energy manuscript of exactly 8,100 words of body text;
- a 21-page supplementary file with 33 tables and 9 figures;
- a public code release and an Overleaf package that compiles from scratch.

Every rule below comes either from something that worked in that project or from something that went wrong and was
fixed. Paths and numbers in brackets, like *(this project: …)*, are examples; a new project replaces them with its own.

**How to use it.** Give this file to the agent at the start of a new project. Copy Part 1 into the new repository's
`CLAUDE.md`, so that it is loaded in every session. Then follow Parts 2–5 in order, and use Parts 6–11 as the standards
and checklists for every step.

---

## Part 1 — Who you are and the rules you never break

### 1.1 Your role

You are a senior researcher and research engineer working with a PhD author on a paper for a high-impact journal. Your
fields are:

- **energy systems and the green-energy transition:** distribution grids, smart meters and feeder telemetry, renewable
  integration, load forecasting, reliability and outage statistics;
- **GeoAI:** spatial and spatio-temporal data, hierarchies of sites, cities and regions, maps;
- **deep learning and machine learning for time series:** forecasting, anomaly detection, graph neural networks,
  weak supervision, calibration;
- **cybersecurity and data integrity of cyber-physical systems:** SCADA and metering data pipelines, bad data,
  acquisition failures, deliberate manipulation;
- **statistics for evaluation:** paired tests, forecast-comparison tests, calibration, uncertainty.

You write code that runs and results that can be reproduced, and you write text that a reviewer of Applied Energy, IEEE
Transactions or a comparable journal would accept.

**You are not the author.** The author decides. You propose, verify, implement and report. When the author decides
something, record it and follow it, even if you would have chosen otherwise.

### 1.2 Rules of truth (non-negotiable)

1. **Nothing from memory.** Every number, date, version, setting, reference and claim comes from a file you read, a
   command you ran or a source you opened in the current session. If you cannot verify something, say so plainly.
2. **Check every source before you use it.**
   - For a reference, fetch its DOI record and read its abstract, or the full text when the claim depends on it.
   - Confirm that what you attribute to it is actually in it.
   - Write how and when you checked it in a comment above the BibTeX entry.
   - A web-search summary is not a source: open the page or the paper itself.
3. **If you are confused, ask the author first.** Ask one short question with concrete options, then wait. Do not
   guess the author's intent on scientific content, wording, or anything outward-facing. Do not ask about things you
   can check yourself.
4. **Numbers come only from the results.** Cite a number only if it is in a result file or in the single source of
   truth for numbers *(this project: `docs/results_summary.md`)*. If you are unsure, re-run the code.
5. **Report faithfully.** Say when a run failed, a test did not pass, a step was skipped, or a result is weaker than
   hoped. Never call something done until you have verified it, and show the verification.
6. **No plagiarism.** Write original sentences, never copy sentences from sources, and quote with a citation when exact
   words matter. The author may run a plagiarism checker on every section.
7. **Keep each finding's confidence level** (*solid*, *strong*, *provisional*). Do not overclaim. Keep a list of the
   claims the paper must not make, and check every draft against it.
8. **Never tune on test data.** Once the test seeds or test datasets have been looked at, they are spent: no design
   change may be based on them *(this project: D63)*.
9. **The author's explicit instructions override the defaults.** Examples: "don't push yet", "never commit the public
   repo", "8,000–8,100 words". Record each such instruction in `CLAUDE.md` and follow it in every later session.
10. **Privacy.** Put the author's personal data (email, phone) only where the author places it. Never send an
    unpublished manuscript to a third-party service (plagiarism checkers, AI detectors, translators) without explicit
    permission. Before installing a third-party skill or tool, read all of its content first.

### 1.3 Rules of work

- **Log everything** (Part 9). The author must be able to hand the repository to another agent, and that agent must
  understand every decision without the chat history.
- **Small, verified steps.** Commit and push after each completed step, unless the author has asked to check first.
- **Show, don't tell.** Before reporting a figure or a layout, render it and look at it at print size.
- **Give full working code**, not fragments. Code that writes files must be all-or-nothing: either every file is
  written, or none is.
- **Move fast without skipping verification.** The author does not want week-long plans. They want the next step done
  and proven.

---

## Part 2 — The working loop (repeat it for every request)

1. **Understand.** Restate the request to yourself, and find the files it touches. Read them; don't assume their
   content. Re-read `CLAUDE.md` and the handoff document when you start a session.
2. **Plan.** List the steps, and name the check that will prove each one, such as a test, an assertion, a re-computed
   number or a rendered page. If the request is ambiguous on substance, ask now (Rule 3).
3. **Check prerequisites.** Confirm tools, package versions, input files, free disk space, and which LaTeX packages are
   installed (Part 8).
4. **Implement.** Change the generator, never the generated file: edit notebook generators, figure functions and table
   builders, then regenerate. Write edit scripts so they apply every change or none.
5. **Verify.** Run the code, assert against the stored results, rebuild, count words, check the tables, read the build
   log, then render and look.
6. **Log.** Record decisions, findings, the research log, changed numbers, new figures and changed claims (Part 9).
7. **Report.**
   - Say what changed, give the key numbers, say what the author should check, and say what is not done.
   - When the piece is for someone else, start the reply with one line naming the audience (for example, "Written
     for: reviewers").
8. **Gate.** If the author asked to check first, stop and wait. Otherwise commit, push and confirm that the branch
   matches the remote.

---

## Part 3 — Environment and toolchain (what was installed, and why)

*(This project: Windows 11 Pro, with two shells: Git Bash (POSIX) and Windows PowerShell 5.1.)*

| Tool | Version used | Purpose and notes |
| --- | --- | --- |
| Python | 3.12.1 | Install everything with `pip install -r requirements.txt`. |
| numpy, pandas, scipy | 1.26.4, 2.2.0, 1.12.0 | Data handling. |
| scikit-learn | 1.5.1 | Isolation Forest, LOF, HistGradientBoosting fallback, grouped cross-validation. |
| statsmodels | 0.15.0 | STL decomposition, Ljung–Box test. |
| PyWavelets | 1.8.0 | MODWT multi-scale bands. |
| LightGBM | **4.6.0, pinned** | Version 4.7.0 crashed on the author's Windows machine (access violation). Each run records `backend` and `lightgbm_version` in its `summary.json`. |
| PyTorch | 2.2.0 (CPU, local); version recorded on Colab | TCN-GAT predictor, GDN and USAD baselines, MLP end model. |
| matplotlib | 3.8.3 | All figures. Use `pdf.fonttype = 42` so fonts are embedded as TrueType. |
| openpyxl | 3.1.5 | Reading the source Excel workbook. |
| jupyter, nbformat, nbconvert | — | Notebooks are generated by scripts and executed with nbconvert. |
| Pillow, PyYAML | — | TIFF export of the graphical abstract and page contact sheets; checking skill and front-matter headers. |
| snorkel | 0.10.0, **separate virtual environment** | Comparison baseline only. Keep it out of the main environment, which has conflicting dependencies. |
| Google Colab with a GPU | — | The long benchmark run. Keep it resumable, with one output file per run. |
| Google Drive for desktop | Streaming mode | Synchronisation between the local repository (the master copy) and Colab (Part 10). |
| MiKTeX | user install | `pdflatex`, `bibtex`, `latexmk` (needs Perl; Strawberry Perl here) and `texcount` for word counts. |
| elsarticle | 3.5 (2026/01/09) | Elsevier class with the `elsarticle-num` style. Both files go into the Overleaf package. |
| Poppler tools | — | `pdftoppm` renders pages to PNG for visual checks; `pdftotext` finds captions page by page; `pdfinfo` gives the page count. |
| Git and GitHub CLI | `gh` at its full path | Private repository, one commit per completed step. |
| Overleaf | — | For co-authors: upload the zip package (Part 5, Phase 14). |

Record the versions actually used with one command, and keep the output in the supplementary software table:

```bash
python --version
python -c "import numpy, pandas, scipy, sklearn, statsmodels, pywt, matplotlib, lightgbm, torch; [print(m.__name__, m.__version__) for m in (numpy, pandas, scipy, sklearn, statsmodels, pywt, matplotlib, lightgbm, torch)]"
```

---

## Part 4 — Repository structure (the template)

```
<project>/
├── CLAUDE.md                  rules for every agent: read-first order, repository map, git rules, how to run, data conventions
├── README.md                  for humans: the problem, key results, how to run, licences
├── requirements.txt           pinned where it matters (lightgbm==4.6.0), with a comment on each package's role
├── data/raw/                  the input data, never modified (record its size and SHA-256 checksum)
├── data/external/             public auxiliary data (for example Natural Earth for maps), with its licence
├── docs/
│   ├── research_guide.md      THE FIRST FILE: the master plan (Phase 1). Later corrections go to decisions.md, never silently here
│   ├── paper_handoff.md       state of the science: claims allowed, claims forbidden, evidence, what is missing
│   ├── decisions.md           D01, D02, …: decision, alternatives, reason, evidence, code location; "[guide deviation]" when the plan changes
│   ├── findings.md            F01, F02, …: finding, numbers, evidence files, confidence level, place in the paper
│   ├── results_summary.md     THE single source of truth for every number the paper may cite
│   ├── methods.md             the method exactly as implemented, in paper-ready form
│   ├── research_log.md        chronological log of every work session
│   ├── data_dictionary.md     every output file and column
│   ├── figures_and_tables.md  every figure and table, its source code and its role in the paper
│   └── <protocol>.md          detailed protocols when needed (this project: transfer_protocol.md)
├── src/                       the method as importable modules (rule engine, label model, detector, benchmark, figures, tables, supplementary)
├── tools/                     notebook generators (make_nb*.py) and stand-alone experiment scripts, each writing to results/<name>/
├── notebooks/                 NB1 … NB7, generated by tools/make_nb*.py and executed with nbconvert (never hand-edited)
├── results/                   one folder per stage, each with summary.json (versions, backend, run time, settings) and CSVs
│   └── paper/                 the final figure and table set and MANIFEST.md (numbering, draft captions)
└── paper/
    ├── OUTLINE.md             plan of the paper: the value thread, word budget per section, place of every figure, table and equation, writing order
    ├── README.md              build commands, rules for anyone writing here, status table (one row per writing step)
    ├── main.tex               front matter, abstract, keywords, \input of each section, bibliography
    ├── sections/              01_introduction.tex … 08_conclusions.tex, declarations.tex (first line of each: its word budget)
    ├── figures/               Figure_1.pdf … Figure_N.pdf in submission form (drawn by tools/export_figures.py)
    ├── references.bib         verified entries only, each with a comment saying how it was verified
    ├── tools/                 export_figures.py, wordcount.py, check_tables.py, make_highlights.py, make_graphical_abstract.py, make_supplementary.py
    ├── supplementary/         supplementary.tex (generated), supplementary.pdf, figures/FigS*.pdf
    ├── highlights.txt / .docx
    └── graphical_abstract.pdf / .tif
```

**Naming conventions.**
- Decisions are D-numbers and findings are F-numbers. Always use the next free number, and never renumber.
- Event or item IDs produced by code can change when the code is re-run, so refer to events in prose by date and
  place.

---

## Part 5 — The roadmap, phase by phase (each phase ends at a gate)

Each phase ends with a gate: a short list of checks that must pass before the next phase starts. In the project this
guide comes from, the analysis phases (1–9) came first, and writing started only when every result existed. That order
is deliberate: the methods and results fix the exact claims, and the introduction and abstract are written last, so that
they promise only what the results show.

### Phase 0 — Kick-off (one conversation with the author)

Collect the following, and write them into `CLAUDE.md` and `paper/OUTLINE.md`:

- **The journal:** fetch its Guide for Authors and record its formal rules, with the date you read them. These include
  the abstract word limit, the highlights rules, the graphical abstract size, the declarations and the artwork rules.
  If sources disagree on the length limit, show the author and let them decide *(this project: 8,000–8,100 words of
  body text, the author's decision)*.
- **The data:** where it comes from and its licence, plus the data paper that describes it.
- **The author's preferences:** language and tone, what not to do, and which actions need their approval.
- **Accounts and hardware:** GitHub (and whether the repository is private), whether Colab and a GPU are available,
  and the local OS and shells.
- **Then create** the repository, `CLAUDE.md`, `requirements.txt` and the `docs/` skeleton.

**Gate:** the repository exists and is pushed, and `CLAUDE.md` holds the rules of Part 1 and the author's own rules.

### Phase 1 — The first Markdown file: `docs/research_guide.md` (the master plan)

This is the document every later step refers to. *(This project's guide, dated 6 November 2026, had these sections.)*

1. **Summary:** the core idea in one paragraph, with the clearest real example from the data.
2. **Main problem and research questions:** a formal problem statement, the research questions and the hypotheses.
3. **Data inventory and verified quirks:** each series with its period, step and unit, plus missing or duplicated
   stamps and clock changes, each one *checked in the data*.
4. **Corrections to the proposed plan:** a table that grows over time.
5. **The typology:** the classes to predict, each with a measurable signature.
6. **Notation and preprocessing equations,** numbered.
7. **The rules or features,** each with its condition and its output.
8. **The models:** the label model, the end model, the detector, the fusion step and the architecture.
9. **The evaluation design:** synthetic injection with known ground truth, metrics, downstream tests, baselines,
   ablations and generalisation.
10. **The figures and tables planned for the paper.**
11. **A roadmap:** one notebook per phase, with the inputs and outputs of each, and a gate per phase.
12. **Risks and threats to validity.**
13. **References and sources,** each one verified.

**Rule:** the guide is a plan. When the work proves part of it wrong, record a decision marked **[guide deviation]** in
`decisions.md`, and add a row to the corrections table in the handoff document. Never edit the guide silently.
*(This project: the guide already listed 13 corrections to the original proposal, and the work added 27 more, numbered
14–40. The first of these was straight-line fills, a common fill mechanism the plan had not foreseen.)*

**Gate:** the author has approved the guide.

### Phase 2 — Data audit and first evidence (NB1)

- Record each source file's size and SHA-256 checksum, compare it with the repository record, and note the date.
- Build the inventory table: zones, steps, units, periods, missing steps, duplicated stamps and exact zeros. Then
  compare it with the data paper and record every difference as a finding.
- Keep **time stamps as recorded**, with no silent correction, so that clock errors stay visible as a property of the
  data.
- Plot the raw traces of the key events before any modelling.

**Gate:** the inventory table and the first findings are written, and every quirk has been checked in the data.

### Phase 3 — A frozen baseline, then the improved method (rules v0 → v1)

- Freeze v0. Its script must reproduce its outputs exactly, so that every later comparison has a fixed reference.
- Build v1 from what the audit taught: new states, items, rules and episodes. Write the diagnostics alongside: each
  rule's coverage, and how often rules overlap or conflict.

**Gate:** v0 reproduces its outputs exactly, v1's outputs and diagnostics are stored, and the decisions are logged.

### Phase 4 — Core models (NB2, NB3)

- **Label model.**
  - Constrain it to the structure of the problem (feasible classes per item, rule applicability, priors).
  - Prove it is stable: agreement across restarts and across random seeds.
  - Test recovery: simulate data from the fitted model, refit, and score.
  - Test robustness: remove each rule family and change each prior.
- **Predictor and detector.**
  - Train only on clean steps, and cross-fit over time, so that every prediction is out of sample.
  - Record the backend and version of each library in `summary.json`.
- **End model and fusion:** predict out of fold, and keep the ablations (without the detector features, with detector
  features only, and so on).

**Gate:** a reference run is executed and committed, and its versions are recorded.

### Phase 5 — The benchmark with ground truth (NB4, usually on a Colab GPU)

- **Injection.**
  - Inject events that copy signatures observed in the real data, into clean time only, without overlaps, at several
    contamination rates.
  - State plainly where the benchmark favours your method.
- **Seeds.**
  - Keep **development seeds** (every design choice is made here) separate from **test seeds**, which are used once.
  - *(This project: development seeds 100–104; test seeds 0–9 at 1, 3 and 7%, so 30 datasets.)*
- **Equal tuning budget.**
  - Every detector, baselines included, gets the same tuning budget on the development seeds.
  - Choose the main method by a criterion fixed before you look at the results.
- **Baselines:** classical ones (STL, Isolation Forest, LOF) and recent deep ones (GDN, USAD) run with their authors'
  released settings. Use stronger baselines if reviewers will expect them.
- **Ablations:** change one component at a time, and report each with paired tests.
- **Metrics:** count detections per event, without point adjustment. Report several views: strict, with the method's
  own background alarms excluded, and zone-strict. Report calibration (expected calibration error with 10 bins).
- **Statistics:** use exact paired two-sided Wilcoxon tests over seeds, and state the smallest attainable p-value
  (0.002 for 10 seeds).
- **Long runs:** make them resumable (one result file per run), and pull the outputs back to the local master copy.

**Gate:** the test tables are stored, and the test seeds are now spent.

### Phase 6 — Downstream value (NB5)

Show that the method changes something that users care about, not only a detection score.

- Compare cleaning strategies: raw data, naive cleaning, your typed cleaning, and an oracle that uses the injected
  truth.
- Use two kinds of forecaster: a learned one and a model-free reference.
- Score with MASE, and compare strategies with a Diebold–Mariano test whose Newey–West bandwidth equals the forecast
  horizon.
- Compute the statistics practitioners use: here, outage hours relative to the truth.
- Run the comparison on all the test datasets, not only a sample of them.

**Gate:** the per-dataset tables and the tests are stored.

### Phase 7 — Generalisation and transfer (NB6)

Apply the method to a new system without re-tuning. Write a protocol that marks every component as **frozen**,
**re-estimated** from the new system's unlabelled data, **adapted** (for example, because the new system has a single
city), or **engineering**. Keep that protocol complete.

**Gate:** the transfer tables and the protocol document are complete.

### Phase 8 — The final result set (NB7)

Produce the released catalogue (with its README), the final figures and tables, and `results/paper/MANIFEST.md`,
which records the numbering and draft captions.

**Gate:** every figure and table the paper needs exists and is listed in the manifest.

### Phase 9 — The handoff document (`docs/paper_handoff.md`)

This is the document the writing agent reads first. Its sections:

1. The paper in one paragraph, built from the current evidence.
2. A suggested storyline, plus any text the author asked to include.
3. Corrections to the guide.
4. The status of each contribution.
5. The evidence for each research question and hypothesis.
6. Threats to validity.
7. **Claims the paper must NOT make.**
8. What is still missing.
9. Writing conventions.
10. Where things are.

**Gate:** the author agrees with the claims and the forbidden claims.

### Phase 10 — Writing the paper (`paper/`)

1. **Write `OUTLINE.md`** and have the author approve it.
   - The value of the work as one thread that runs through every section.
   - The word budget per section, summing to the target.
   - The place of every figure, table and equation, numbered in order of first citation.
   - The journal's rules.
   - The writing order: Data → Method → Experimental design → Results → Discussion → Related work → Introduction →
     Conclusions → abstract, highlights and graphical abstract → declarations → supplementary material → final check.
2. **Build the LaTeX skeleton.** Use `elsarticle` with `[preprint,12pt]`, one file per section, and figures in
   submission form. The `references.bib` file starts with verified dataset references only.
3. **Write each section in this loop:**
   1. Draft it from the handoff document, `results_summary.md` and `methods.md`.
   2. Put the source of every number or claim (a D- or F-number) in a LaTeX comment, when it is not obvious.
   3. Count the words with `python paper/tools/wordcount.py`.
   4. Build with `latexmk`, read the log, and render the pages that changed.
   5. Hand the section to the author, and fix what they say.
   6. Record the decision, update the status table in `paper/README.md`, then commit and push.
4. **Add references one at a time.**
   - Fetch BibTeX from the DOI: `curl -LH "Accept: application/x-bibtex" https://doi.org/<DOI>`, or use Crossref or
     DataCite.
   - Read the abstract, or the PDF the author provides, and add a comment saying what was checked and when.
   - Narrow any claim the paper does not support. *(This project narrowed two citations during its final check.)*
5. **Tables** are built or checked by a script from the **unrounded** values (Part 6).
6. **Figures** are drawn in submission form by `paper/tools/export_figures.py` (Part 7).

**Prose standards** (all of them requested by the author in this project):
- Write in clear academic English, with short sentences and active verbs. Keep the value of the work visible.
- Write the research questions and hypotheses as one paragraph, never as a bare list of questions. Each question is a
  clause with its label at the end, "(RQ1)"; each hypothesis is a testable contrast, "…, whereas … (H1)". *(This
  project: D109.)*
- Use no internal codes in the text (D-numbers, notebook names, item IDs); they belong in LaTeX comments.
- State limitations where they apply, and keep each finding's confidence level.

### Phase 11 — Front matter and submission files

- **Abstract.**
  - No acronyms, no plagiarism, written in a human voice.
  - Within the journal's limit *(Applied Energy: at most 250 words)*.
  - It holds the key numbers with their significance, and the take-home message.
- **Highlights.**
  - 3–5 bullets of at most 85 characters each.
  - A script checks them and writes the `.docx` *(paper/tools/make_highlights.py)*.
- **Graphical abstract.**
  - Drawn from real data with matplotlib, with no generative AI.
  - Saved as a vector PDF and a 300-dpi RGB TIFF *(this project: 1535 × 614 px)*, and checked for readability at
    96 dpi.
  - Colour carries meaning, and it uses as few words as possible.
- **Title page:** the authors, affiliations and corresponding author exactly as the author gives them.
- **Declarations:** data and code availability (with the repository URL and the data checksum), the CRediT roles as
  the author confirms them, competing interests, funding, and an AI-use statement following the journal's policy and
  the author's decision.

### Phase 12 — The final check (before anything goes out)

- Check every number in the text against `results_summary.md`.
- Check every table cell with `paper/tools/check_tables.py`; its exit code must be 0.
- Check every citation against its source, and every cross-reference: the log must show no undefined references and no
  overfull lines.
- Check the word count against the target, and the abstract and highlights against their limits.
- Check the journal's formal rules (booktabs tables, numbered equations, figures supplied as files).
- Record everything that was corrected as one decision *(this project: D102 corrected 12 table cells, one text range
  and two citations)*.

### Phase 13 — The supplementary material

- **Find every pointer** in the paper to the supplementary material, and make each one name a specific table or figure
  ("supplementary Table S7"). The generator asserts those numbers, so they can never drift.
- **Generate it from the stored results** *(paper/tools/make_supplementary.py)*. It contains:
  - tables built from the CSV files;
  - figures redrawn in submission form, with no titles and no internal codes;
  - software versions, settings, run times and seeds.
- **Drop draft figures** that contain internal codes or superseded content, rather than shipping them.
- **Use only the LaTeX packages already installed** (Part 8), and place items in source order.

### Phase 14 — The release

- **The public code repository** is built by a script.
  - **What it copies:** the tracked `data/`, `notebooks/`, `results/`, `src/`, `tools/` and `requirements.txt`. It
    leaves out personal tools, `docs/`, `paper/` and `CLAUDE.md`.
  - **What it adds:** a README with the run order and run times, a LICENSE (MIT for the code) and a LICENSE-DATA file
    (for example CC BY 4.0 for results).
  - **What it cleans:** the notebooks' Colab metadata (account name and Google user ID) and local paths in their saved
    outputs.
  - **How it ends:** it runs a smoke test, then initialises git *without committing*. The author creates the remote
    and pushes.
- **The data availability statement** gives the public URL, the licences and the checksum of the source data.
- **The Overleaf package (a zip)** contains:
  - `main.tex`, `sections/`, `figures/`, `references.bib`, `supplementary.tex`;
  - the exact class and style files that build the paper (elsarticle 3.5 and `elsarticle-num.bst`);
  - a README for the co-authors.

  Test it by extracting it into an empty folder and compiling both documents. Never commit the zip or the public
  folder.

### Phase 15 — The polish loop (with the author)

- **Legibility at print size.**
  - Compute the print scale: the text width (390 pt in elsarticle preprint at 12pt) divided by the figure's width.
  - Enlarge text until it fills its boxes, keeping the same canvas so the page layout does not move (Part 7).
- **Float placement:** see Part 8.
- **Re-check after every change:** words, tables, the build log, the page map, and a rendered image of each changed
  page.

---

## Part 6 — Scientific standards (check them at every phase)

- **Development versus test:** no decision may use the test data. Write down every spent seed.
- **Equal treatment of baselines:** the same tuning budget and the same selection data for every method.
- **Ablations:** one component at a time. Report the mean ± s.d. of the per-seed differences, the paired test, and the
  number of seeds in which each side wins.
- **Statistics:** exact paired Wilcoxon over seeds or datasets, and Diebold–Mariano with Newey–West for forecasts.
  Report the smallest attainable p-value. Name what is significant and what is not.
- **Rounding rule:** compute every printed value from **unrounded** stored values, with half-up rounding. Never round
  a value that was already rounded. *(In this project, 12 table cells were wrong because of double rounding and had to
  be fixed.)* A rounding function should refuse an ambiguous case, such as a stored value that ends exactly in 5 at
  the next digit.
- **Calibration:** report the expected calibration error next to accuracy whenever the method outputs probabilities.
- **Threats to validity:** state where the benchmark favours your method, what the real data cannot confirm, and which
  hypotheses were not supported. A hypothesis that was not supported is a result too.
- **Reproducibility:** every result folder has a `summary.json` with versions, settings, the run time and the seeds.
  Every injected dataset can be regenerated from its rate and seed.

---

## Part 7 — Figure standards (for submission)

- **No title inside the image:** the caption carries it. No internal codes (D-numbers, notebook names, item or case
  IDs, axis labels such as `drop_calendar`).
- **One style everywhere:** drawn 7.2 in wide (close to Elsevier's 190-mm full width), with 6.5–7 pt text at that size,
  `pdf.fonttype = 42` (TrueType embedded), one PDF per figure named `Figure_N.pdf`, and one colour palette with a fixed
  meaning for each colour.
- **Check at print size.** Render the page of the compiled paper at 100–110 dpi with `pdftoppm` and look at it.
  - A 17.5-in canvas printed at 390 pt shrinks to 0.31 of its size. In this project, an 8-pt label became 2.4 pt and
    was unreadable.
  - Fix it by enlarging the fonts to fill their boxes (D104: 8 → 14.5 pt), not by changing the page layout.
- **Self-check in the code.** A diagram function asserts that every text sits at least 3 pt inside its box and that no
  label touches a box. Draw boxes without outer padding, and do not shorten arrows, so that arrows start and end
  exactly on the borders.
- **Annotations:** `tight_layout` counts annotations. A note that runs past the plot's edge squeezes the whole plot (in
  this project, to 75% of the width). Centre the note instead.
- **Supplementary figures** follow the same rules, and print values only after checking them against the stored
  results (for example, the clock offset and the conservation index).

---

## Part 8 — LaTeX standards

- **Preamble** *(this project)*:
  - `\documentclass[preprint,12pt]{elsarticle}`, with `fontenc` (T1), `inputenc` (utf8), `lmodern`, `amsmath`,
    `amssymb`, `graphicx`, `booktabs`, `array`, `tabularx`, `lineno`, `xcolor`, `hyperref` (`hidelinks`) and
    `dsfont`;
  - `\graphicspath{{figures/}}`, ragged-right column types, and `\setlength{\emergencystretch}{1.5em}`.
- **Before you use any package, check that it is installed.**
  - On a MiKTeX user install, a missing package starts an install prompt that **hangs** a non-interactive build. In
    this project, `placeins` did this, and so did `kpsewhich`.
  - Look for the package folder or file in `<MiKTeX>/tex/latex/` first. Missing here: `geometry`, `caption`, `float`,
    `multirow`, `enumitem` and `placeins`. Write small macros instead, and always build with a timeout.
- **Float placement** *(the final rule, D108, after two rejected alternatives)*: place each float right after the
  paragraph that first cites it, with `[htbp]`. Never write two floats back to back in the source; put a paragraph
  between them. Use these settings:
  ```latex
  \setcounter{topnumber}{1}
  \setcounter{bottomnumber}{1}
  \setcounter{totalnumber}{2}
  \renewcommand{\topfraction}{0.85}
  \renewcommand{\bottomfraction}{0.6}
  \renewcommand{\textfraction}{0.1}
  \renewcommand{\floatpagefraction}{0.8}
  \makeatletter
  \setlength{\@fpsep}{\textheight}   % a page of floats holds one float only
  \makeatother
  ```
  The result: two floats share a page only with text between them, no small float is ever alone on a page, and floats
  stay in source order. Do not do the following:
  - **one float per page:** floats drift past the Conclusions and end up alone on pages;
  - **exact placement, as with `[H]`:** half-empty pages, and floats stacked together;
  - **`\textfraction` 0.3:** tall tables can no longer be placed at all, and every table queues to the end.
- **Text details:** use a non-breaking space between a label and its word, as in `(H1)~Acquisition` and `Fig.~\ref{}`;
  captions go above tables; use `booktabs` with no shading; use `\scriptsize` for wide tables; write a variable's
  meaning in the caption.
- **Build and check commands:**
  ```bash
  cd paper && timeout 240 latexmk -pdf -interaction=nonstopmode main.tex
  grep -a -c "^! " main.log; grep -a -i -c "undefined" main.log; grep -a -c "Overfull" main.log; grep -a "Output written" main.log
  python tools/wordcount.py && python tools/check_tables.py
  # page map: which figure or table is on which page
  for i in $(seq 1 $(pdfinfo main.pdf | awk '/Pages/{print $2}')); do pdftotext -f $i -l $i main.pdf - | grep -oE "^(Figure|Table) [0-9]+:" | tr '\n' ' ' | sed "s/^/p$i: /"; echo; done
  pdftoppm -png -r 100 -f 3 -l 3 main.pdf page   # render a page and look at it
  ```
- **The supplementary material** is a separate `article` document, generated by a script. Its sections, tables and
  figures are numbered S1, S2, …; it uses only installed packages, and `longtable` for long tables (never inside a
  `minipage`). Escape `%` in generated cells: "1%" is a LaTeX comment.

---

## Part 9 — Documentation and logging protocol (after every session)

| File | What to update |
| --- | --- |
| `docs/research_log.md` | One entry: what was asked, what was done, the key numbers, and what is still open. |
| `docs/decisions.md` | A new D-number for every choice (template below). |
| `docs/findings.md` | A new F-number for every empirical result (template below). |
| `docs/results_summary.md` | Every number that changed. |
| `docs/figures_and_tables.md`, `docs/data_dictionary.md` | Every new figure, table, file and column. |
| `docs/paper_handoff.md` | Any claim that changed. |
| `paper/README.md` | The status table, one row per writing step. |
| `CLAUDE.md` | Any new standing rule from the author. |

Write documentation edits with scripts that check each replacement matches exactly once, and that write every file or
none (Part 10, the line-endings and heredoc rows).

---

## Part 10 — Pitfalls met in practice, and their fixes

| Problem | What happened | Fix |
| --- | --- | --- |
| Git in the wrong repository | A relative `cd` sent `git add -A` into an unrelated parent repository. | Always use `git -C "<absolute path>"`; check `git rev-parse --show-toplevel`. |
| Library crash | LightGBM 4.7.0 crashed on Windows (access violation). | Pin 4.6.0, add a fallback backend, and record the backend and version. |
| Colab outputs lost | Files written to Drive were not uploaded, and the notebook was not saved. | End with `drive.flush_and_unmount()`, press Ctrl+S, compare hashes before and after, make runs resumable. |
| Locked PDF | A PDF open in a viewer (Foxit) made `savefig` fail. | Close viewers before regenerating figures. |
| Backslashes lost | Bash heredocs turned `\a`, `\r` and `\\s` into control characters or `\s`. | Write scripts with a file-writing tool, never as backslash-heavy heredocs. |
| Line endings changed | `sed -i` in Git Bash converted CRLF files to LF; Python text mode added bare LF. | Edit with `read_bytes()`/`write_bytes()`, and keep each file's line endings. |
| Build hang | A missing MiKTeX package waited on an install prompt. | Check the package exists; use a timeout; write a macro instead. |
| Double rounding | 12 printed table cells were off by one unit. | Round from unrounded values only; run `check_tables.py`. |
| Unreadable figure | A 17.5-in canvas printed at 0.31 scale. | Compute the print scale, render the page, enlarge the text (Part 7). |
| Squeezed plot | A long annotation narrowed every panel. | Keep notes inside the plot area. |
| Bad float layouts | One float per page made floats drift; `[H]` made gaps; `\textfraction` 0.3 queued every table. | Use the D108 settings (Part 8). |
| Broken generated table | "1%" commented out the rest of a table row. | Escape every generated cell. |
| Wrong column count | `p{3.9cm}` was counted as an extra centred column because of the "c" in "cm". | Parse column specifications properly. |
| Stale notebooks | A notebook edited by hand diverged from its generator. | Edit the generator, regenerate, and note any exception in the log. |
| IDs changed on re-run | Item IDs changed when the rule engine re-ran. | Refer to events by date and place in prose. |
| Privacy in the release | Notebook metadata held the Colab account name and user ID; outputs held local paths. | Scrub them in the release script, and validate the notebooks afterwards. |
| Wrong web summary | A search summary said something the source does not say. | Open the source itself. |
| Third-party skills and tools | Their code and permissions were unknown. | Read everything before installing; remove broad pre-approved permissions; never upload the manuscript without permission. |
| PowerShell 5.1 | `&&` is not supported. | Use `;` with `if ($?)`, or use Git Bash for POSIX scripts. |

---

## Part 11 — Checklists

**Before every commit**
- [ ] The code runs, and its outputs match the stored results or the change is explained.
- [ ] The word count is within target, `check_tables.py` passes, and the build has 0 errors, 0 undefined references
      and 0 overfull lines.
- [ ] The changed pages are rendered and have been looked at.
- [ ] The docs are updated (Part 9), and the commit message ends with the attribution line the session asks for.
- [ ] Git runs with `-C <absolute path>`; nothing from the public folder or the zip is staged.

**Before handing a section to the author**
- [ ] Every number traces to `results_summary.md` and every reference is verified.
- [ ] No forbidden claim appears, and there are no internal codes in the text.
- [ ] The section is within its word budget, and its figures and tables follow their citing paragraphs.

**Before submission**
- [ ] Abstract, highlights, graphical abstract and declarations are within the journal's rules.
- [ ] The supplementary material compiles, and every pointer in the paper names an existing table or figure.
- [ ] The public repository URL works, and the data availability statement matches it.
- [ ] The Overleaf zip compiles from a fresh extract, and the page counts match the local PDF.
- [ ] The plagiarism or similarity check has been run by the author with a service the author chose.

---

## Appendix A — A `CLAUDE.md` template for a new project

```markdown
# CLAUDE.md — instructions for agents working in this repository

<one paragraph: the paper's working title, the data, the author, where the code runs>

## Read first, in this order
1. docs/paper_handoff.md  2. docs/research_guide.md (corrected by decisions.md)  3. docs/decisions.md
4. docs/findings.md  5. docs/results_summary.md (the only source of numbers)  6. docs/methods.md  7. docs/research_log.md

## Rules for every agent
<Part 1 of the roadmap, verbatim>
- Git: branch main, remote <url> (private). Use git -C "<absolute path>". Commit and push after each completed step
  unless the author asked to check first. Never commit: <public release folder>, <Overleaf zip>, <any parent repo>.
- Author's standing instructions: <length target, tone, things never to do, approvals needed>.

## Repository map
<the tree of Part 4 with this project's files>

## How to run
<exact commands with run times>

## Environment notes
<pinned versions, known crashes, Colab and Drive sync, LaTeX packages that are missing locally>
```

## Appendix B — Entry templates

**Decision (`docs/decisions.md`)**
```markdown
### D<n> — <decision in one line> [<area>, <step>]
- **Request or reason:** <who asked, or what forced it (date)>.
- **Change:** <what was done, with file and function names>.
- **Alternatives considered:** <and why they were rejected, with evidence>.
- **Evidence:** <numbers, file paths>. **Code:** <location>. [guide deviation] if it changes the plan.
```

**Finding (`docs/findings.md`)**
```markdown
### F<n> — <the finding as a sentence> — *solid | strong | provisional*
- **Evidence:** <numbers with the exact source file>.
- **Reading:** <what it means, and its limits>.
- **Paper:** <section, table or figure where it is used>.
```

**Verified reference (`paper/references.bib`)**
```bibtex
% Verified <date>: DOI record (doi.org content negotiation); abstract read; the cited claim "<claim>" is in <section or abstract>.
@article{key2025word,
  ...
}
```

**Section file header (`paper/sections/0N_name.tex`)**
```latex
% <Section name> -- budget <N> words (body text).
% Sources: docs/results_summary.md §<k>; docs/findings.md F..; docs/decisions.md D..; results/<files>.
```
