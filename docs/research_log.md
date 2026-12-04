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
