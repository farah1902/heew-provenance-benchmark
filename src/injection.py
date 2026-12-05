"""NB3 injection (guide §11): gap model from HEEW's raw gaps, source stretches, seeded gap injection.

Definitions (D27):
- Building gap: a run of raw-missing cells (empty or <= -0.01; R1) strictly between the building's first and last
  valid raw reading of that variable (interior runs; leading runs are "not installed", trailing runs are not bounded
  by readings).
- Campus-wide episode of variable k: a run of hours where >= 50 % of the active buildings (between their first and
  last valid raw reading of k) are raw-missing in k: the G rule of D15 applied to k (for Electricity it is G).
- p_sim (event share): campus-wide episodes / (campus-wide episodes + building gaps that touch no campus-wide hour).
- Target groups: the four communities CN01-CN04 (disjoint; their union is the region). Source stretches of a group:
  maximal runs of hours with Magg = 1 for that community (every non-EX member M = 1 or not installed; not G, B, C).
  Eligible cells: members with M = 1 at those hours.
- Injection at rate r: events are drawn until the injected cells reach r x the eligible cells of the group.
  With probability p_sim an event is simultaneous: length from the campus-wide episode lengths, every eligible member
  of the group over those hours. Otherwise one member, length from the building gap lengths, placed uniformly among
  the positions where that member is eligible for the whole length. Events never overlap; a length that fits nowhere
  is redrawn (the redraws are counted, so the truncation of long gaps is visible).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from heew_io import GRID, runs_of
from provenance import active_span, campus_gap_flags, valid_raw

GROUPS = ("CN01", "CN02", "CN03", "CN04")
RATES = (0.005, 0.02, 0.08)
DEV_SEEDS = (100, 101, 102, 103, 104)
TEST_SEEDS = tuple(range(10))          # run once, after the design is frozen (D08); never here


def raw_missing(raw: np.ndarray) -> np.ndarray:
    raw = np.asarray(raw, float)
    with np.errstate(invalid="ignore"):
        return np.isnan(raw) | (raw <= -0.01)


def campus_episodes(raw_b: np.ndarray) -> np.ndarray:
    """Hours of campus-wide gaps of one variable (G rule of D15 on that variable's raw data). (NT,) bool."""
    return campus_gap_flags(raw_b).G.values


def building_gaps(raw_b: np.ndarray, campus: np.ndarray) -> pd.DataFrame:
    """Interior raw-missing runs per building: row, start, length, touches_campus (overlaps a campus-wide hour)."""
    miss = raw_missing(raw_b)
    act = active_span(raw_b)
    rows = []
    for i in range(raw_b.shape[0]):
        st, ln = runs_of(miss[i] & act[i])
        for s, L in zip(st, ln):
            rows.append((i, int(s), int(L), bool(campus[s:s + L].any())))
    return pd.DataFrame(rows, columns=["row", "start", "length", "touches_campus"])


def gap_model(raw_b: np.ndarray) -> dict:
    """Empirical gap model of one variable (D27)."""
    campus = campus_episodes(raw_b)
    gaps = building_gaps(raw_b, campus)
    st, ln = runs_of(campus)
    solo = gaps[~gaps.touches_campus]
    n_sim, n_solo = len(ln), len(solo)
    return dict(building_lengths=solo.length.to_numpy(), sim_lengths=ln.astype(int),
                sim_starts=st.astype(int), p_sim=n_sim / (n_sim + n_solo) if n_sim + n_solo else 0.0,
                n_building_gaps=int(len(gaps)), n_building_gaps_solo=int(n_solo), n_campus_episodes=int(n_sim),
                cells_building_gaps=int(gaps.length.sum()), cells_solo=int(solo.length.sum()),
                cells_campus_hours=int(campus.sum()), gaps=gaps)


def eligible_cells(M: np.ndarray, magg_row: np.ndarray, rows: np.ndarray) -> np.ndarray:
    """(len(rows), NT) bool: members with M = 1 at the group's Magg hours."""
    return M[rows] & np.asarray(magg_row, bool)[None, :]


def stretches(magg_row: np.ndarray) -> pd.DataFrame:
    st, ln = runs_of(magg_row)
    return pd.DataFrame(dict(start=st, length=ln, start_time=GRID[st].strftime("%Y-%m-%d %H:00")))


def _place(rng: np.random.Generator, free: np.ndarray, L: int) -> int | None:
    """Uniform start s with free[s:s+L] all True, or None."""
    st, ln = runs_of(free)
    ok = ln >= L
    if not ok.any():
        return None
    w = (ln[ok] - L + 1).astype(float)
    j = rng.choice(np.flatnonzero(ok), p=w / w.sum())
    return int(st[j] + rng.integers(0, ln[j] - L + 1))


def inject(rng: np.random.Generator, elig: np.ndarray, rate: float, model: dict, max_redraw: int = 1000
           ) -> tuple[np.ndarray, list[dict]]:
    """Inject gaps into one group. elig: (n_members, NT) bool. Returns (mask, events)."""
    n_mem, nt = elig.shape
    target = int(round(rate * elig.sum()))
    mask = np.zeros_like(elig)
    events = []
    group_hours = elig.any(0)
    redraws = 0
    done = 0
    while done < target:
        if redraws > max_redraw * 10:
            break
        if rng.random() < model["p_sim"] and len(model["sim_lengths"]):
            L = int(rng.choice(model["sim_lengths"]))
            free = group_hours & ~mask.any(0)
            s = _place(rng, free, L)
            if s is None:
                redraws += 1
                continue
            hit = elig[:, s:s + L] & ~mask[:, s:s + L]
            mask[:, s:s + L] |= hit
            done += int(hit.sum())
            events.append(dict(kind="simultaneous", member=-1, start=s, length=L, cells=int(hit.sum())))
        else:
            L = int(rng.choice(model["building_lengths"]))
            i = int(rng.integers(0, n_mem))
            s = _place(rng, elig[i] & ~mask[i], L)
            if s is None:
                redraws += 1
                continue
            mask[i, s:s + L] = True
            done += L
            events.append(dict(kind="building", member=i, start=s, length=L, cells=L))
    for e in events:
        e["redraws_total"] = redraws
    return mask, events
