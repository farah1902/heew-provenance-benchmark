"""Gate before NB4 (D22): run our C-BDG2 (`src/cbdg2.py`) on BDG2's raw meters and compare with BDG2's released
cleaned meters (Zenodo v1.0, D12).

For each meter type, three outputs of the notebook's code are compared with the released `<meter>_cleaned.csv`:
  zero_rules  : raw with step 1 (electricity zeros) or step 2 (zero runs, cnt > 24) -> notebook output `_cleaned`
  outliers    : raw with step 3 (S-H-ESD on the raw values, + 9999)                  -> notebook output `_cleaned1`
  both        : raw with steps 1/2 and 3 (the procedure as the notebook describes it; our V3)
A cell agrees when both files are NaN, or both hold the same value (|diff| <= 1e-9 * max(1, |value|)).

Output: results/cbdg2_check/agreement.csv, removed_cells.csv, column_mismatch.csv, summary.json.
Run from the repository root (about 10 min with 7 workers):  python -E -P -X utf8 tools/check_cbdg2.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
import cbdg2  # noqa: E402

ROOT = REPO / "data" / "raw" / "bdg2" / "v1.0"
OUT = REPO / "results" / "cbdg2_check"
METERS = ["electricity", "chilledwater", "gas", "hotwater", "irrigation", "solar", "steam", "water"]


def release_dir() -> Path:
    d = [p for p in ROOT.iterdir() if p.is_dir()]
    if len(d) != 1:
        sys.exit("expected one folder in data/raw/bdg2/v1.0 (run tools/get_data.py --bdg2-only)")
    return d[0]


def same(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    na, nb = np.isnan(a), np.isnan(b)
    with np.errstate(invalid="ignore"):
        eq = np.abs(a - b) <= 1e-9 * np.maximum(1.0, np.abs(b))
    return (na & nb) | (~na & ~nb & eq)


def main() -> int:
    t0 = time.time()
    rel = release_dir()
    OUT.mkdir(parents=True, exist_ok=True)
    rows, rem_rows, col_rows, status_rows = [], [], [], []
    for meter in METERS:
        t1 = time.time()
        raw = pd.read_csv(rel / "data" / "meters" / "raw" / f"{meter}.csv")
        cln = pd.read_csv(rel / "data" / "meters" / "cleaned" / f"{meter}_cleaned.csv")
        assert list(raw.columns) == list(cln.columns) and (raw.timestamp == cln.timestamp).all()
        t_ns = pd.to_datetime(raw.timestamp, format="%Y-%m-%d %H:%M:%S").values.astype("datetime64[ns]").astype(np.int64)
        R = raw.iloc[:, 1:].to_numpy(float).T                     # (n_columns, n_hours)
        Crel = cln.iloc[:, 1:].to_numpy(float).T
        res = cbdg2.clean_matrix(R, meter, t_ns)
        rz, rs = res["removed_zero"], res["removed_shesd"]
        variants = {"zero_rules": rz, "outliers": rs, "both": rz | rs}
        has = ~np.isnan(R)
        rel_removed = has & np.isnan(Crel)
        for name, mask in variants.items():
            ours = R.copy()
            ours[mask] = np.nan
            ag = same(ours, Crel)
            our_removed = has & mask
            tp = int((our_removed & rel_removed).sum())
            rows.append(dict(meter=meter, variant=name, columns=R.shape[0], cells=R.size, raw_values=int(has.sum()),
                             agree_all_cells_pct=100 * ag.mean(), agree_raw_value_cells_pct=100 * ag[has].mean(),
                             release_removed=int(rel_removed.sum()), ours_removed=int(our_removed.sum()),
                             removed_in_both=tp, removed_only_release=int((rel_removed & ~our_removed).sum()),
                             removed_only_ours=int((our_removed & ~rel_removed).sum()),
                             columns_identical=int(ag.all(1).sum())))
        ours = R.copy()
        ours[rs] = np.nan
        ag = same(ours, Crel)
        for i in np.flatnonzero(~ag.all(1)):
            col_rows.append(dict(meter=meter, column=raw.columns[1 + i], raw_values=int(has[i].sum()),
                                 release_removed=int(rel_removed[i].sum()), ours_removed=int((has[i] & rs[i]).sum()),
                                 only_release=int((rel_removed[i] & ~rs[i]).sum()),
                                 only_ours=int((has[i] & rs[i] & ~rel_removed[i]).sum()),
                                 shesd_status=res["status"][i]))
        rem_rows.append(dict(meter=meter, release_removed=int(rel_removed.sum()),
                             release_removed_zeros=int((rel_removed & (R == 0)).sum()),
                             release_zeros_kept=int((~np.isnan(Crel) & (Crel == 0)).sum()),
                             release_values_changed=int((has & ~np.isnan(Crel) & ~same(R, Crel)).sum()),
                             release_values_added=int((~has & ~np.isnan(Crel)).sum())))
        st = pd.Series(res["status"]).value_counts().to_dict()
        status_rows.append(dict(meter=meter, **{f"shesd_{k}": int(v) for k, v in st.items()}))
        print(f"{meter}: {R.shape[0]} columns, {round(time.time() - t1)} s", flush=True)
    A = pd.DataFrame(rows)
    A.round(4).to_csv(OUT / "agreement.csv", index=False)
    pd.DataFrame(rem_rows).to_csv(OUT / "removed_cells.csv", index=False)
    pd.DataFrame(col_rows).to_csv(OUT / "column_mismatch.csv", index=False)
    z = ROOT.parent / "building-data-genome-project-2-v1.0.zip"
    md5 = hashlib.md5(z.read_bytes()).hexdigest() if z.exists() else None
    best = A.loc[A.groupby("meter").agree_raw_value_cells_pct.idxmax(), ["meter", "variant"]]
    S = dict(release=rel.name, zip_md5=md5, zip_md5_ok=md5 == "44393dc4cf61e84dec105e955368c890",
             runtime_s=round(time.time() - t0, 1), shesd_status=status_rows,
             best_variant_per_meter=dict(zip(best.meter, best.variant)),
             agreement=A.round(4).to_dict("records"))
    (OUT / "summary.json").write_text(json.dumps(S, indent=1, default=float), encoding="utf-8")
    print(A[["meter", "variant", "agree_raw_value_cells_pct", "release_removed", "ours_removed", "removed_in_both",
             "columns_identical", "columns"]].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
