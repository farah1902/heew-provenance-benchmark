"""The cleaners compared in NB3 (guide §11): C0, C-lin, C-snaive, C-HEEW, C-BDG2.

Every cleaner takes one variable's raw building matrix with the injected cells emptied (NaN) and returns the cleaned
matrix and a mask of the cells it changed (deleted or replaced) among the cells that had a value before cleaning.
Input of C0, C-lin, C-snaive, C-BDG2: the valid raw values (Eq. 1; other cells NaN). Input of C-HEEW: the raw values
with their codes (TCCA reads the codes itself), as the HEEW cleaning does.

  C0        nothing (NaN kept)
  C-lin     linear interpolation of NaN runs <= 3 h with a value on both sides (as R6)
  C-snaive  weekly seasonal naive: a NaN cell takes the value at t - 168 k for the smallest k >= 1 with a value; if
            none, t + 168 k for the smallest k; otherwise stays NaN (D27)
  C-HEEW    src/tcca.py::tcca_column per column (HEEW's cleaning re-implemented exactly, D14). Its output -1
            (HEEW's code for "no value": leading runs, deleted columns, random draws of -1; F14) is read as deleted
            (NaN), so it is neither a fill nor a value (D29, our reading)
  C-BDG2    src/cbdg2.py::clean_matrix (S-H-ESD outliers only, D23; no guard, D28); removes, never fills
"""
from __future__ import annotations

import numpy as np

import cbdg2
import tcca
from provenance import valid_raw
from versions import r6_fill_short_gaps

CLEANERS = ("C0", "C-lin", "C-snaive", "C-HEEW", "C-BDG2")
WEEK = 168


def seasonal_naive(x: np.ndarray, period: int = WEEK) -> np.ndarray:
    """Fill NaN cells of each row from t - period * k (smallest k), else t + period * k."""
    x = np.array(x, float, copy=True)
    one = x.ndim == 1
    x = np.atleast_2d(x)
    n = x.shape[1]
    src = x.copy()
    out = x.copy()
    todo = np.isnan(out)
    for direction in (-1, 1):
        k = 1
        while todo.any() and k * period < n:
            sh = direction * k * period
            cand = np.full_like(src, np.nan)
            if sh < 0:
                cand[:, -sh:] = src[:, :n + sh]
            else:
                cand[:, :n - sh] = src[:, sh:]
            take = todo & ~np.isnan(cand)
            out[take] = cand[take]
            todo &= ~take
            k += 1
    return out[0] if one else out


def run(name: str, raw_inj: np.ndarray, var: str, workers: int | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Apply cleaner `name` to raw_inj (n_series, NT; raw values with codes, injected cells NaN).
    Returns (cleaned values, changed mask: cells with a value before cleaning that were deleted or replaced).
    Deleted = changed & NaN in the output; replaced = changed & a value in the output."""
    raw_inj = np.atleast_2d(np.asarray(raw_inj, float))
    base = np.where(valid_raw(raw_inj), raw_inj, np.nan)
    had = ~np.isnan(base)
    if name == "C0":
        return base, np.zeros_like(had)
    if name == "C-lin":
        y, _ = r6_fill_short_gaps(base, 3)
        return y, np.zeros_like(had)
    if name == "C-snaive":
        return seasonal_naive(base), np.zeros_like(had)
    if name == "C-HEEW":
        y = np.empty_like(base)
        for i in range(raw_inj.shape[0]):
            y[i] = tcca.tcca_column(raw_inj[i])[0]
        y[y == -1] = np.nan                                  # HEEW's -1 = no value (deleted / not installed)
        with np.errstate(invalid="ignore"):
            changed = had & ~(np.abs(y - base) <= 1e-9 * np.maximum(1.0, np.abs(base)))   # NaN output -> changed
        return y, changed
    if name == "C-BDG2":
        res = cbdg2.clean_matrix(base, var, workers=workers)
        return res["value"], res["removed"] & had
    raise ValueError(name)
