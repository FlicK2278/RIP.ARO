from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class MDIConfig:
    group_col: str = "supplier"
    date_col: str = "date"
    anomaly_window_days: int = 7
    consistency_window_days: int = 14
    eps: float = 1e-9


def _mdi_status(score: float) -> str:
    if score <= 20:
        return "Stable"
    if score <= 40:
        return "Drift"
    if score <= 60:
        return "Micro-Disruption"
    if score <= 80:
        return "High Risk"
    return "Critical"


def compute_mdi_scores(
    df: pd.DataFrame, metrics: list[str], baseline_stats: pd.DataFrame, config: MDIConfig | None = None
) -> pd.DataFrame:
    """
    Micro-Disruption Index (MDI), 0-100:
      40% baseline deviation + 40% TDV + 20% hybrid (anomaly rate + consistency).
    """
    if config is None:
        config = MDIConfig()

    required_cols = {"baseline_deviation_score", "tdv_score", "is_anomaly"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"MDI requires columns missing from dataframe: {sorted(missing)}")

    out = df.copy()
    out[config.date_col] = pd.to_datetime(out[config.date_col])
    out = out.sort_values([config.group_col, config.date_col]).reset_index(drop=True)

    def _consistency_score_for_row(supplier: str, row: pd.Series) -> float:
        baseline = baseline_stats.loc[supplier] if supplier in baseline_stats.index else None
        if baseline is None:
            return 0.0

        ratios = []
        for metric in metrics:
            recent_std_col = f"{metric}_std_14d"
            if recent_std_col not in row:
                continue
            baseline_std = float(baseline.get(f"{metric}_std", 0.0))
            recent_std = float(row.get(recent_std_col, 0.0))
            ratio = recent_std / (baseline_std + config.eps)
            ratios.append(ratio)

        if not ratios:
            return 0.0

        # Map 1.0x -> 0, 2.0x -> 100, clipped.
        ratio_mean = float(np.mean(ratios))
        score = ((ratio_mean - 1.0) / 1.0) * 100.0
        return float(np.clip(score, 0.0, 100.0))

    parts: list[pd.DataFrame] = []
    for supplier, g in out.groupby(config.group_col, sort=False):
        g = g.sort_values(config.date_col).copy()

        anomaly_rate = (
            g["is_anomaly"].astype(float).rolling(window=config.anomaly_window_days, min_periods=1).mean()
        )
        g["anomaly_rate_7d"] = anomaly_rate
        g["anomaly_rate_score"] = np.clip(anomaly_rate * 100.0, 0.0, 100.0)

        g["consistency_score"] = [_consistency_score_for_row(supplier, g.iloc[i]) for i in range(len(g))]
        g["hybrid_score"] = 0.5 * g["anomaly_rate_score"] + 0.5 * g["consistency_score"]
        g["hybrid_score"] = np.clip(g["hybrid_score"], 0.0, 100.0)

        g["mdi_score"] = (
            0.4 * g["baseline_deviation_score"].astype(float)
            + 0.4 * g["tdv_score"].astype(float)
            + 0.2 * g["hybrid_score"].astype(float)
        )
        g["mdi_score"] = np.clip(g["mdi_score"], 0.0, 100.0)
        g["mdi_status"] = g["mdi_score"].apply(_mdi_status)
        parts.append(g)

    return pd.concat(parts, axis=0, ignore_index=True)
