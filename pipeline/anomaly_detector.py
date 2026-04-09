from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


@dataclass(frozen=True)
class AnomalyConfig:
    group_col: str = "supplier"
    contamination: float = 0.1
    random_state: int = 42


def detect_anomalies(df: pd.DataFrame, feature_cols: list[str], config: AnomalyConfig | None = None) -> pd.DataFrame:
    """
    Fit one Isolation Forest per supplier and append:
    - is_anomaly (bool)
    - anomaly_score (float; lower typically worse)
    """
    if config is None:
        config = AnomalyConfig()

    if df.empty:
        return df.copy()

    out = df.copy()

    parts: list[pd.DataFrame] = []
    for _, g in out.groupby(config.group_col, sort=False):
        g = g.copy()
        X = g[feature_cols].replace([np.inf, -np.inf], np.nan)
        X = X.ffill().bfill().fillna(0.0)

        model = Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "iforest",
                    IsolationForest(
                        contamination=config.contamination,
                        random_state=config.random_state,
                        n_estimators=200,
                    ),
                ),
            ]
        )
        model.fit(X)

        X_scaled = model.named_steps["scaler"].transform(X)
        preds = model.named_steps["iforest"].predict(X_scaled)
        scores = model.named_steps["iforest"].score_samples(X_scaled)

        g["is_anomaly"] = preds == -1
        g["anomaly_score"] = scores.astype(float)
        parts.append(g)

    return pd.concat(parts, axis=0, ignore_index=True)
