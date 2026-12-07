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


class _Windows:
    """Stands in for neuralforecast's flattened window tensor [Ws * n_series, L + h, C, 1] (series-major order) and
    builds only the windows it is indexed with. view: temporal.unfold(-1, L + h, step), [n_series, C, Ws, L + h] (no
    copy); keep: flat indices of the windows neuralforecast keeps for training, or None (all windows)."""

    def __init__(self, view, keep):
        self.view, self.keep, self.ws = view, keep, view.shape[2]
        n = view.shape[0] * view.shape[2] if keep is None else int(keep.numel())
        self.shape = (n, view.shape[3], view.shape[1], 1)

    def __len__(self):
        return self.shape[0]

    def __getitem__(self, idx):
        import torch
        i = torch.as_tensor(np.asarray(idx, dtype=np.int64), device=self.view.device)
        if self.keep is not None:
            i = self.keep[i]
        return self.view[i // self.ws, :, i % self.ws, :].permute(0, 2, 1).contiguous().unsqueeze(-1)


def _create_windows_lowmem(self, batch, step):
    """neuralforecast 3.0.2 `BaseModel._create_windows` for univariate models without static columns, with the same
    cut-offs, padding and training-window filter, but it returns a `_Windows` instead of the flattened tensor of every
    window. neuralforecast then draws the same `windows_batch_size` indices and gets the same values, so fits and
    predictions are unchanged; the memory of a step no longer grows with the series length. The library builds every
    window of a batch of series first: on Colab's T4 (14.6 GiB) the N-HiTS h = 1 fit asked for 17.7 GiB (32 series,
    25,968 windows of 337 hours, 17 columns; 2026-12-07)."""
    import torch
    import torch.nn.functional as F
    assert not self.MULTIVARIATE and batch.get("static", None) is None
    window_size = self.input_size + self.h
    temporal_cols, temporal = batch["temporal_cols"], batch["temporal"]
    if step == "train":
        assert self.windows_batch_size is not None
        if self.val_size + self.test_size > 0:
            temporal = temporal[:, :, :-self.val_size - self.test_size]
        temporal = self.padder_train(temporal)
        if temporal.shape[-1] < window_size:
            raise Exception("Time series is too short for training, consider setting a smaller input size or set "
                            "start_padding_enabled=True")
        view = temporal.unfold(dimension=-1, size=window_size, step=self.step_size)
        # the library keeps a window when the available mask sums to > 0 over its input part and over its output part;
        # the mask is >= 0, so that is "holds a cell > 0", counted here with a cumulative sum
        avail = temporal[:, temporal_cols.get_loc("available_mask")] > 0
        cs = F.pad(avail.long().cumsum(-1), (1, 0))
        start = torch.arange(view.shape[2], device=temporal.device) * self.step_size
        keep = (cs[:, start + self.input_size] - cs[:, start]) > 0
        if self.h > 0:
            keep &= (cs[:, start + window_size] - cs[:, start + self.input_size]) > 0
        keep = torch.nonzero(keep.flatten()).squeeze(1)
        if keep.numel() == 0:
            raise Exception("No windows available for training")
        return _Windows(view, keep), None, batch.get("static_cols", None)
    if step == "predict":
        initial_input = temporal.shape[-1] - self.test_size
        if initial_input <= self.input_size:
            temporal = F.pad(temporal, pad=(self.input_size - initial_input, 0), mode="constant", value=0.0)
        predict_step_size = self.predict_step_size
        temporal = temporal[:, :, -self.input_size - self.test_size:]
    elif step == "val":
        predict_step_size = self.step_size
        cutoff = -self.input_size - self.val_size - self.test_size
        temporal = temporal[:, :, cutoff:-self.test_size] if self.test_size > 0 else temporal[:, :, cutoff:]
        if temporal.shape[-1] < window_size:
            initial_input = temporal.shape[-1] - self.val_size
            temporal = F.pad(temporal, pad=(self.input_size - initial_input, 0), mode="constant", value=0.0)
    else:
        raise ValueError(f"Unknown step {step}")
    if step == "predict" and self.test_size == 0 and len(self.futr_exog_list) == 0:
        temporal = F.pad(temporal, pad=(0, self.h), mode="constant", value=0.0)
    view = temporal.unfold(dimension=-1, size=window_size, step=predict_step_size)
    return _Windows(view, None), None, batch.get("static_cols", None)


def _lowmem(base):
    """The model class with `_create_windows_lowmem` (same name, so neuralforecast labels it as before)."""
    return type(base.__name__, (base,), {"_create_windows": _create_windows_lowmem})


def make_model(model: str, horizon: str, cfg: dict, seed: int, futr_cols: list[str], hist_cols: list[str],
               max_steps: int, val_check_steps: int, patience: int, accelerator: str, lowmem: bool = True):
    """lowmem=False: the library's own window code (only for the equivalence test, tests/test_deep_lowmem.py)."""
    import neuralforecast
    from neuralforecast.losses.pytorch import MAE
    from neuralforecast.models import NHITS, PatchTST
    assert neuralforecast.__version__ == NF_VERSION, neuralforecast.__version__   # _create_windows_lowmem copies 3.0.2
    if lowmem:
        NHITS, PatchTST = _lowmem(NHITS), _lowmem(PatchTST)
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


def budget_stats(valid_traj: list, window: int = 100) -> dict:
    """D49 item 3: per fit, from the validation trajectory [(step, loss), ...]: the step with the lowest loss, the
    slope of the loss over the last `window` steps (loss per step, from the check `window` steps before the last), and
    `improving` = slope < 0 (the loss still fell over the last window). Without two checks `window` apart: NaN, None."""
    if not valid_traj:
        return dict(best_step=None, best_loss=np.nan, last_step=None, slope_last=np.nan, improving=None)
    steps = np.array([s for s, _ in valid_traj], float)
    loss = np.array([v for _, v in valid_traj], float)
    i = int(np.nanargmin(loss))
    j = np.flatnonzero(steps == steps[-1] - window)
    slope = float((loss[-1] - loss[j[-1]]) / window) if len(j) else np.nan
    return dict(best_step=int(steps[i]), best_loss=float(loss[i]), last_step=int(steps[-1]), slope_last=slope,
                improving=bool(slope < 0) if np.isfinite(slope) else None)


def mase(pred: np.ndarray, truth: np.ndarray, cells: np.ndarray, scale: np.ndarray) -> np.ndarray:
    """Per series: mean |pred - truth| / scale over the cells (NaN without a cell or a scale)."""
    ok = cells & np.isfinite(truth) & np.isfinite(pred) & np.isfinite(scale)[:, None]
    e = np.where(ok, np.abs(np.nan_to_num(pred) - np.nan_to_num(truth)), 0.0)
    n = ok.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, e.sum(1) / np.maximum(n, 1) / scale, np.nan)
