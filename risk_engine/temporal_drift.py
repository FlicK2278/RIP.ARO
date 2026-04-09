from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats


@dataclass(frozen=True)
class TDVConfig:
    group_col: str = "supplier"
    date_col: str = "date"
    window_days: int = 21
    eps: float = 1e-9
    # Metrics where *lower* is worse should be listed here (we invert slope).
    lower_is_worse: tuple[str, ...] = ("on_time_rate",)


def compute_tdv_scores(
    df: pd.DataFrame, metrics: list[str], baseline_stats: pd.DataFrame, config: TDVConfig | None = None
) -> pd.DataFrame:
    """
    Temporal Drift Velocity (TDV): rate of degradation per week (0-100).

    For each supplier/day and for each metric:
      - fit linear regression over last `window_days` observations
      - convert slope/day to slope/week
      - normalize by baseline std (volatility) to map to 0-100
    """
    if config is None:
        config = TDVConfig()

    if df.empty:
        return df.copy()

    out = df.copy()
    out[config.date_col] = pd.to_datetime(out[config.date_col])
    out = out.sort_values([config.group_col, config.date_col]).reset_index(drop=True)

    lower_is_worse = set(config.lower_is_worse)

    def _metric_tdv(values: np.ndarray, metric: str, baseline_std: float) -> float:
        if len(values) < 2:
            return 0.0
        x = np.arange(len(values), dtype=float)
        slope, _, _, _, _ = stats.linregress(x, values)

        # Normalize direction: "worse" => positive.
        degradation_per_day = (-slope) if metric in lower_is_worse else slope
        weekly = degradation_per_day * 7.0
        weekly_worse = max(0.0, float(weekly))

        denom = 2.0 * float(baseline_std) + config.eps
        score = (weekly_worse / denom) * 100.0
        return float(np.clip(score, 0.0, 100.0))

    parts: list[pd.DataFrame] = []
    for supplier, g in out.groupby(config.group_col, sort=False):
        g = g.sort_values(config.date_col).copy()

        baseline = baseline_stats.loc[supplier] if supplier in baseline_stats.index else None

        tdv_scores = []
        for metric in metrics:
            std = float(baseline.get(f"{metric}_std", 0.0)) if baseline is not None else 0.0
            metric_scores = []
            series = g[metric].astype(float).to_numpy()
            for i in range(len(g)):
                start = max(0, i - config.window_days + 1)
                metric_scores.append(_metric_tdv(series[start : i + 1], metric, std))
            col = f"tdv_{metric}"
            g[col] = metric_scores
            tdv_scores.append(g[col])

        g["tdv_score"] = pd.concat(tdv_scores, axis=1).mean(axis=1)
        g["tdv_score"] = np.clip(g["tdv_score"], 0.0, 100.0)
        parts.append(g)

    return pd.concat(parts, axis=0, ignore_index=True)
