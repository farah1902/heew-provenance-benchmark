"""P3 gate: do the ported audit scripts reproduce the P0 audit?

Compares the regenerated audit (results/audit/) with the reference report docs/HEEW_audit.md:
  1. archive hash and size (header of the reference vs results/audit/cache/zip_sha256.txt);
  2. the Section 5.1 table (cell counts by provenance category), cell by cell, and the same counts in sec5.json;
  3. every markdown table of results/audit/HEEW_audit.md vs the reference, matched by heading and order
     (if the regenerated report exists). Tables whose differences are expected (runtimes, script line counts,
     ported paths) are listed separately.

Writes results/audit/repro_check.json. Exit code 1 if check 1 or 2 fails.
Usage (from the repository root): python -E -P -X utf8 tools/check_audit_repro.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
REF = REPO / "docs" / "HEEW_audit.md"
AUD = REPO / "results" / "audit"
NEW = AUD / "HEEW_audit.md"
# rows allowed to differ: (heading, first cell). Runtimes change every run; script line counts changed with the port.
EXPECTED_ROWS = {("HEEW dataset: data-quality audit", "Total runtime")}
EXPECTED_TABLES = {"Scripts and outputs"}
# columns allowed to differ (wall-clock seconds of the authors' scripts in the re-run)
EXPECTED_COLS = {"5.8 Running the authors' code on the released raw data": {"seconds"}}


def tables_by_heading(text: str) -> list[tuple[str, int, list[str]]]:
    """(heading, index within heading, table lines) for every markdown table."""
    out, head, k, cur = [], "(header)", 0, []
    for line in text.splitlines() + [""]:
        if line.startswith("#"):
            head, k = line.lstrip("#").strip(), 0
        if line.startswith("|"):
            cur.append(line)
        elif cur:
            out.append((head, k, cur))
            k, cur = k + 1, []
    return out


def section_table(text: str, heading_prefix: str) -> list[str]:
    for head, k, t in tables_by_heading(text):
        if head.startswith(heading_prefix) and k == 0:
            return t
    raise SystemExit(f"no table under heading {heading_prefix!r}")


def main() -> int:
    ref = REF.read_text(encoding="utf-8")
    res = {}

    # 1. hash
    m = re.search(r"`HEEW-20250912\.zip`, ([\d,]+) bytes, SHA-256 `([0-9a-f]{64})`", ref)
    ref_size, ref_sha = int(m.group(1).replace(",", "")), m.group(2)
    sha, name, size = (AUD / "cache" / "zip_sha256.txt").read_text().split()
    res["hash"] = dict(reference_sha256=ref_sha, reproduced_sha256=sha, reference_bytes=ref_size,
                       reproduced_bytes=int(size), match=(sha == ref_sha and int(size) == ref_size))

    # 2. Section 5.1
    t_ref = section_table(ref, "5.1 ")
    t_new = section_table((AUD / "out" / "sec5.md").read_text(encoding="utf-8"), "5.1 ")
    cells_ref = [[c.strip() for c in row.strip("|").split("|")] for row in t_ref]
    cells_new = [[c.strip() for c in row.strip("|").split("|")] for row in t_new]
    diff = [(i, j, a, b) for i, (ra, rb) in enumerate(zip(cells_ref, cells_new))
            for j, (a, b) in enumerate(zip(ra, rb)) if a != b]
    J5 = json.loads((AUD / "out" / "sec5.json").read_text(encoding="utf-8"))
    hdr = cells_ref[0]
    json_mismatch = []
    for row in cells_ref[2:]:
        var, vals = row[0], dict(zip(hdr[1:], row[1:]))
        for col, txt in vals.items():
            key = "filled_total" if col.startswith("filled_total") else col
            got = J5["categories"][var].get(key)
            if key == "filled_total":
                c = J5["categories"][var]
                got = c["filled_from_empty"] + c["filled_from_code"] + c["replaced_value"]
            if got != int(txt.replace(",", "")):
                json_mismatch.append((var, col, txt, got))
    res["sec5_1"] = dict(rows=len(cells_ref) - 2, cells_compared=sum(len(r) for r in cells_ref[2:]),
                         same_shape=len(cells_ref) == len(cells_new) and all(len(a) == len(b) for a, b in zip(cells_ref, cells_new)),
                         cells_differing=len(diff), json_mismatches=json_mismatch,
                         match=(len(cells_ref) == len(cells_new) and not diff and not json_mismatch))

    # 3. whole report, table by table
    if NEW.exists():
        A = {(h, k): t for h, k, t in tables_by_heading(ref)}
        B = {(h, k): t for h, k, t in tables_by_heading(NEW.read_text(encoding="utf-8"))}
        same = sorted(k for k in A if k in B and A[k] == B[k])
        differ = sorted(k for k in A if k in B and A[k] != B[k])
        only = sorted(set(A) ^ set(B))
        def drop_cols(t, head):
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in t]
            keep = [i for i, c in enumerate(cells[0]) if c not in EXPECTED_COLS.get(head, set())]
            return ["| " + " | ".join(r[i] for i in keep) + " |" for r in cells]

        def row_diff(a, b, head):
            a, b = drop_cols(a, head), drop_cols(b, head)
            ka = {r.split("|")[1].strip(): r for r in a[2:]}
            kb = {r.split("|")[1].strip(): r for r in b[2:]}
            return sorted(k for k in set(ka) | set(kb) if ka.get(k) != kb.get(k)) + (["(header row)"] if a[:2] != b[:2] else [])
        rows = {f"{h} #{k}": row_diff(A[(h, k)], B[(h, k)], h) for h, k in differ}
        expected = {t: (r or [f"only columns {sorted(EXPECTED_COLS[t.rsplit(' #', 1)[0]])}"])
                    for t, r in rows.items() if t.rsplit(" #", 1)[0] in EXPECTED_TABLES
                    or all((t.rsplit(" #", 1)[0], x) in EXPECTED_ROWS for x in r)}
        res["report_tables"] = dict(
            reference_tables=len(A), regenerated_tables=len(B), identical=len(same),
            differing_expected=expected,
            differing_unexpected={t: r for t, r in rows.items() if t not in expected},
            missing_or_extra=[f"{h} #{k}" for h, k in only])
        # whole text, line endings ignored, after undoing the path rename of the port (D10)
        import difflib
        la = ref.splitlines()
        lb = [re.sub(r"(results|src)/audit/", "audit/", l) for l in NEW.read_text(encoding="utf-8").splitlines()]
        dl = [l for l in difflib.unified_diff(la, lb, lineterm="", n=0)
              if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        res["report_text"] = dict(reference_lines=len(la), regenerated_lines=len(lb),
                                  changed_lines_after_path_rename=dl)
    else:
        res["report_tables"] = "results/audit/HEEW_audit.md not built yet"

    (AUD / "repro_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    ok = res["hash"]["match"] and res["sec5_1"]["match"]
    print("GATE", "PASS" if ok else "FAIL", "(hash + Section 5.1)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
