# Research log

One entry per work session: what was asked, what was done, key numbers, what is open.

---

## 2026-12-04 — P3 step 1: repository set-up
- **Asked:** start P3. Set up `heew-provenance-benchmark/` with the playbook layout, write `CLAUDE.md`, seed
  `docs/decisions.md` and `docs/findings.md` from the guide's seed entries, port the audit scripts into `src/audit/`
  and confirm they reproduce the audit's hash and §5.1 counts, check the HEEW and BDG2 licences. Commit and push after
  each step.
- **Done:** own git repository (checked `git rev-parse --show-toplevel`; the home folder is an unrelated repo),
  playbook layout, `CLAUDE.md`, `README.md`, `.gitignore`, docs skeleton. D01–D09 and F01–F10 written (F01–F10 cite
  `docs/HEEW_audit.md`). Planning documents copied in: `RESEARCH_PLAYBOOK.md`, `docs/research_guide.md` (v1.0),
  `docs/HEEW_audit.md`, `docs/HEEW_verdict.md`, `docs/HEEW_audit_prompt.md`, `docs/RESEARCH_AGENT_ROADMAP.md`.
- **Open:** step 2 (audit port and reproduction check), step 3 (licences).

## 2026-12-04 — P3 step 2: data fetcher, audit port, gate check
- **Done:** `tools/get_data.py` copies (or downloads from figshare) `HEEW-20250912.zip` into `data/raw/`, checks size,
  SHA-256 and the figshare MD5, extracts it all-or-nothing (153 CSV per folder), clones the authors' code at 3d8575f
  into `data/external/` and copies the paper PDF there. Audit scripts ported to `src/audit/` with path-only changes
  (D10). Ran a00 (301 s), a_paper_tables and a01–a09 (≈ 1 min), all exit code 0.
- **Gate (guide §17 P3): PASS.** Hash and size match; §5.1 table 36/36 cells identical; full provenance mask
  identical (F11). Output: `results/audit/repro_check.json`.
- **Open:** a05b (re-run of the authors' code, ≈ 23 min) then a05c, a10, a11 to rebuild the full report and compare
  every table with `docs/HEEW_audit.md`; licences (step 3).
