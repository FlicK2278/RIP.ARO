from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class BaselineConfig:
    group_col: str = "supplier"
    date_col: str = "date"
    baseline_days: int = 30
    eps: float = 1e-9


def compute_baseline_stats(df: pd.DataFrame, metrics: list[str], config: BaselineConfig | None = None) -> pd.DataFrame:
    """
    Compute baseline mean/std per supplier using the first N days.
    Returns a dataframe indexed by supplier with columns: {metric}_mean, {metric}_std.
    """
    if config is None:
        config = BaselineConfig()

    if df.empty:
        return pd.DataFrame()

    tmp = df.copy()
    tmp[config.date_col] = pd.to_datetime(tmp[config.date_col])
    tmp = tmp.sort_values([config.group_col, config.date_col]).reset_index(drop=True)

    tmp["_day_idx"] = tmp.groupby(config.group_col).cumcount() + 1
    baseline = tmp[tmp["_day_idx"] <= config.baseline_days]

    grouped = baseline.groupby(config.group_col)[metrics].agg(["mean", "std"])
    grouped.columns = [f"{metric}_{stat}" for metric, stat in grouped.columns]
    grouped = grouped.fillna(0.0)
    return grouped


def add_baseline_deviation_scores(
    df: pd.DataFrame, baseline_stats: pd.DataFrame, metrics: list[str], config: BaselineConfig | None = None
) -> pd.DataFrame:
    """
    Add per-metric z-score deviation + aggregate baseline_deviation_score (0-100).

    Mapping: |z| of 3.0 -> 100 (clipped).
    """
    if config is None:
        config = BaselineConfig()

    out = df.copy()
    out[config.date_col] = pd.to_datetime(out[config.date_col])
    out = out.sort_values([config.group_col, config.date_col]).reset_index(drop=True)

    def _score_z(z: pd.Series) -> pd.Series:
        return (np.clip(z / 3.0, 0.0, 1.0) * 100.0).astype(float)

    deviation_scores = []
    for metric in metrics:
        mean_col = f"{metric}_mean"
        std_col = f"{metric}_std"
        merged = out[[config.group_col, metric]].merge(
            baseline_stats[[mean_col, std_col]], left_on=config.group_col, right_index=True, how="left"
        )
        mean = merged[mean_col].fillna(0.0)
        std = merged[std_col].fillna(0.0)
        z = (merged[metric] - mean).abs() / (std + config.eps)
        out[f"{metric}_z_abs"] = z
        out[f"{metric}_deviation_score"] = _score_z(z)
        deviation_scores.append(out[f"{metric}_deviation_score"])

    out["baseline_deviation_score"] = pd.concat(deviation_scores, axis=1).mean(axis=1)
    out["baseline_deviation_score"] = np.clip(out["baseline_deviation_score"], 0.0, 100.0)
    return out

