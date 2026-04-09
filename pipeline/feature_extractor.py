from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class FeatureConfig:
    group_col: str = "supplier"
    date_col: str = "date"
    windows: tuple[int, ...] = (7, 14)


def extract_features(df: pd.DataFrame, metrics: list[str], config: FeatureConfig | None = None) -> pd.DataFrame:
    """
    Add rolling micro-signal features per supplier/day.

    Output keeps original columns and appends rolling mean/std and delta-style features.
    """
    if config is None:
        config = FeatureConfig()

    if df.empty:
        return df.copy()

    out = df.copy()
    out[config.date_col] = pd.to_datetime(out[config.date_col])
    out = out.sort_values([config.group_col, config.date_col]).reset_index(drop=True)

    out["fulfillment_rate"] = 1.0 - out["partial_shipments_rate"]

    group = out.groupby(config.group_col, sort=False)
    for metric in metrics:
        for w in config.windows:
            out[f"{metric}_mean_{w}d"] = group[metric].transform(lambda s: s.rolling(window=w, min_periods=1).mean())
            out[f"{metric}_std_{w}d"] = group[metric].transform(
                lambda s: s.rolling(window=w, min_periods=2).std(ddof=0)
            )

        out[f"{metric}_delta_vs_mean_7d"] = out[metric] - out[f"{metric}_mean_7d"]
        out[f"{metric}_mean_7d_minus_14d"] = out[f"{metric}_mean_7d"] - out[f"{metric}_mean_14d"]
        out[f"{metric}_diff_1d"] = group[metric].diff().fillna(0.0)

    std_cols = [c for c in out.columns if c.endswith("_std_7d") or c.endswith("_std_14d")]
    out[std_cols] = out[std_cols].fillna(0.0)
    return out
