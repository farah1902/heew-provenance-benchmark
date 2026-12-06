"""NB4 deep models (N-HiTS, PatchTST; neuralforecast 3.0.2): inputs, windows, one fit and the 2017 prediction
(guide §8; D06, D38 item 7, D45).

Inputs (D06): the version's values, scaled by the series' own-version scale (D38 item 3); a missing input is filled
with the filled value 168 h earlier (else 24 h earlier, else 0) and flagged in a mask channel ("filled", a historical
exogenous column; N-HiTS only, because neuralforecast's PatchTST takes no exogenous columns). Targets are never
filled: neuralforecast's `available_mask` is the version's target indicator, so the training and validation losses
skip non-target cells. Future exogenous columns (N-HiTS): hour, weekday and month as sine/cosine pairs, the US
federal holiday flag, and the version's weather (z-scored on the training years; gaps interpolated) as a perfect
forecast (guide §8).

Windows: h = 1 uses windows ending at every hour (step 1); day-ahead uses 24-step outputs issued at 23:00 (step 24;
the input size is a multiple of 24 and every series starts at 00:00, so each output window is one calendar day).
The development fold fits on 2014-2016 with early stopping on the version's 2017 targets (val_size = 8,760), then
predicts every hour of 2017 from windows that use no value after their issue hour.

The numpy helpers import without neuralforecast; `make_model` and `fit_predict` import it when called.
"""
from __future__ import annotations

import time

import numpy as np
import pandas as pd

H = {"h1": 1, "da": 24}
STEP = {"h1": 1, "da": 24}
NF_VERSION = "3.0.2"
CAL_COLS = ["hour_sin", "hour_cos", "wd_sin", "wd_cos", "month_sin", "month_cos", "holiday"]

# One configuration per model for the timing check (D45): the library's defaults inside D38's restricted space
# (input size 336, learning rate 1e-3) and the largest windows batch of the Auto space (1,024; conservative).
# N-HiTS: scaler "identity". neuralforecast scales every exogenous column per window with the model's scaler, and
# binary or slow columns (holiday, filled, month) have an IQR or s.d. near 0 inside a window, so "robust" and
# "standard" blow them up (local check, 2026-12-06: 2017 E^meas MASE 10.3 and 14.0 after 30 steps, against 0.91 with
# "identity"). y is already divided by its own-version scale (D38 item 3) and the weather is z-scored.
TIMING_CONFIGS = {
    "NHITS": dict(input_size=336, learning_rate=1e-3, batch_size=32, windows_batch_size=1024, scaler_type="identity",
                  n_pool_kernel_size=[2, 2, 1], n_freq_downsample=[168, 24, 1]),
    "PatchTST": dict(input_size=336, learning_rate=1e-3, batch_size=32, windows_batch_size=1024, scaler_type="identity",
                     hidden_size=128, n_heads=16, patch_len=16, stride=8, revin=True),
}


def snaive_fill(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inputs only (D06). x: (n, T) with NaN where missing -> (filled, was_missing). A missing cell takes the filled
    value 168 h earlier, else 24 h earlier (first week), else 0 (first day)."""
    out = np.array(x, np.float64, copy=True)
    miss = ~np.isfinite(out)
    for t in np.flatnonzero(miss.any(0)):
        m = miss[:, t]
        out[m, t] = out[m, t - 168] if t >= 168 else (out[m, t - 24] if t >= 24 else 0.0)
    return out, miss


def calendar_features(ds: pd.DatetimeIndex, holiday: np.ndarray) -> pd.DataFrame:
    """(T, 7): sine/cosine of hour, weekday and month, and the holiday flag."""
    hr, wd, mo = ds.hour.values, ds.dayofweek.values, ds.month.values - 1
    two_pi = 2 * np.pi
    return pd.DataFrame({"hour_sin": np.sin(two_pi * hr / 24), "hour_cos": np.cos(two_pi * hr / 24),
                         "wd_sin": np.sin(two_pi * wd / 7), "wd_cos": np.cos(two_pi * wd / 7),
                         "month_sin": np.sin(two_pi * mo / 12), "month_cos": np.cos(two_pi * mo / 12),
                         "holiday": np.asarray(holiday, float)})


def weather_features(w: np.ndarray, train: np.ndarray, names: list[str]) -> pd.DataFrame:
    """(T, k): weather with gaps linearly interpolated (ends: nearest value), z-scored on the training hours; a column
    with no value becomes 0."""
    d = pd.DataFrame(np.asarray(w, float), columns=[f"w_{c}".replace(" ", "_") for c in names]).interpolate(limit_direction="both")
    a = d.to_numpy()
    mu = np.nanmean(np.where(np.asarray(train, bool)[:, None], a, np.nan), axis=0)
    sd = np.nanstd(np.where(np.asarray(train, bool)[:, None], a, np.nan), axis=0)
    sd = np.where(np.isfinite(sd) & (sd > 0), sd, 1.0)
    z = np.nan_to_num((a - np.nan_to_num(mu)) / sd, nan=0.0)
    return pd.DataFrame(z, columns=d.columns)


def long_frame(names: list[str], ds: pd.DatetimeIndex, y_in: np.ndarray, avail: np.ndarray,
               futr: pd.DataFrame | None, filled: np.ndarray | None) -> pd.DataFrame:
    """Long data frame for neuralforecast: unique_id, ds, y, available_mask, futr columns, 'filled'."""
    n, T = y_in.shape
    assert list(names) == sorted(names), "series names must be sorted (neuralforecast sorts by unique_id)"
    assert len(ds) == T and np.isfinite(y_in).all()
    df = pd.DataFrame({"unique_id": np.repeat(np.asarray(names), T), "ds": np.tile(ds.values, n),
                       "y": y_in.ravel().astype(np.float32), "available_mask": avail.ravel().astype(np.float32)})
    if futr is not None:
        for c in futr.columns:
            df[c] = np.tile(futr[c].to_numpy(np.float32), n)
    if filled is not None:
        df["filled"] = filled.ravel().astype(np.float32)
    return df


def make_model(model: str, horizon: str, cfg: dict, seed: int, futr_cols: list[str], hist_cols: list[str],
               max_steps: int, val_check_steps: int, patience: int, accelerator: str):
    from neuralforecast.losses.pytorch import MAE
    from neuralforecast.models import NHITS, PatchTST
    common = dict(h=H[horizon], input_size=cfg["input_size"], learning_rate=cfg["learning_rate"],
                  max_steps=max_steps, val_check_steps=val_check_steps, early_stop_patience_steps=patience,
                  batch_size=cfg["batch_size"], windows_batch_size=cfg["windows_batch_size"],
                  inference_windows_batch_size=cfg.get("inference_windows_batch_size", 8192),
                  step_size=STEP[horizon], scaler_type=cfg["scaler_type"], random_seed=seed, loss=MAE(),
                  valid_loss=MAE(), enable_progress_bar=False, enable_model_summary=False, logger=False,
                  enable_checkpointing=False, accelerator=accelerator, devices=1)
    if model == "NHITS":
        return NHITS(**common, futr_exog_list=futr_cols, hist_exog_list=hist_cols,
                     n_pool_kernel_size=cfg["n_pool_kernel_size"], n_freq_downsample=cfg["n_freq_downsample"])
    if model == "PatchTST":                    # neuralforecast's PatchTST takes no exogenous columns
        return PatchTST(**common, hidden_size=cfg["hidden_size"], n_heads=cfg["n_heads"], patch_len=cfg["patch_len"],
                        stride=cfg["stride"], revin=cfg["revin"])
    raise ValueError(model)


def fit_predict(model_obj, df: pd.DataFrame, names: list[str], val_size: int, pred_hours: int) -> dict:
    """Fit with early stopping on the last val_size hours, then predict the last pred_hours hours (every window step
    of the model). Returns pred (n, pred_hours) in the frame's y units, times and trajectories."""
    from neuralforecast import NeuralForecast
    nf = NeuralForecast(models=[model_obj], freq="h")
    t0 = time.perf_counter()
    nf.fit(df=df, val_size=val_size)
    t_fit = time.perf_counter() - t0
    m = nf.models[0]
    uids = [str(u) for u in np.asarray(nf.uids)]
    assert uids == list(names), "series order differs from neuralforecast's"
    m.set_test_size(pred_hours)
    t0 = time.perf_counter()
    raw = m.predict(nf.dataset, step_size=m.step_size)
    t_pred = time.perf_counter() - t0
    n = len(names)
    assert pred_hours % m.h == 0 and raw.shape[0] == n * pred_hours, (raw.shape, n, pred_hours)
    pred = raw[:, 0].reshape(n, pred_hours)
    tr = [(int(s), float(v)) for s, v in getattr(m, "train_trajectories", [])]
    va = [(int(s), float(v)) for s, v in getattr(m, "valid_trajectories", [])]
    return dict(pred=pred, fit_s=t_fit, predict_s=t_pred, steps=tr[-1][0] if tr else None, train_traj=tr,
                valid_traj=va)


def mase(pred: np.ndarray, truth: np.ndarray, cells: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Per series: mean |pred - truth| / scale over the cells (NaN without a cell or a scale)."""
    ok = cells & np.isfinite(truth) & np.isfinite(pred) & np.isfinite(scale)[:, None]
    e = np.where(ok, np.abs(np.nan_to_num(pred) - np.nan_to_num(truth)), 0.0)
    n = ok.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, e.sum(1) / np.maximum(n, 1) / scale, np.nan)
