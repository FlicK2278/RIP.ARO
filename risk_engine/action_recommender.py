from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ActionConfig:
    max_actions: int = 3


def recommend_actions_for_latest(latest: pd.DataFrame, config: ActionConfig | None = None) -> pd.DataFrame:
    """
    Demo-ready, explainable action recommender.

    Input: one-row-per-supplier snapshot (latest day).
    Output: one-row-per-action with supplier + action + cost + expected MDI reduction + ROI.
    """
    if config is None:
        config = ActionConfig()

    rows: list[dict] = []

    for _, r in latest.iterrows():
        supplier = str(r["supplier"])
        mdi = float(r.get("mdi_score", 0.0))
        tdv = float(r.get("tdv_score", 0.0))
        dev = float(r.get("baseline_deviation_score", 0.0))
        anomaly_rate = float(r.get("anomaly_rate_7d", 0.0))
        rpi = float(r.get("rpi_score", 0.0))

        candidates: list[dict] = []

        if tdv >= 60:
            candidates.append(
                {
                    "action": "Executive escalation + supplier ops review (stabilize trend)",
                    "estimated_cost_usd": 2000,
                    "expected_mdi_reduction": 18,
                }
            )
            candidates.append(
                {
                    "action": "Increase buffer stock for 2 weeks (absorb drift)",
                    "estimated_cost_usd": 12000,
                    "expected_mdi_reduction": 28,
                }
            )

        if dev >= 55 or anomaly_rate >= 0.25:
            candidates.append(
                {
                    "action": "Shift 30–50% volume to alternate supplier (reduce exposure)",
                    "estimated_cost_usd": 8000,
                    "expected_mdi_reduction": 25,
                }
            )

        if rpi >= 35:
            candidates.append(
                {
                    "action": "Prioritize downstream protection: dual-source critical BOM items",
                    "estimated_cost_usd": 15000,
                    "expected_mdi_reduction": 20,
                }
            )

        if not candidates:
            candidates.append(
                {
                    "action": "Continue monitoring; no immediate intervention required",
                    "estimated_cost_usd": 0,
                    "expected_mdi_reduction": 0,
                }
            )

        # De-dupe by action text, then rank by ROI (risk points reduced per $1k).
        uniq: dict[str, dict] = {}
        for c in candidates:
            uniq.setdefault(c["action"], c)
        candidates = list(uniq.values())

        for c in candidates:
            cost = float(c["estimated_cost_usd"])
            red = float(c["expected_mdi_reduction"])
            roi = (red / (cost / 1000.0)) if cost > 0 else (0.0 if red == 0 else np.inf)
            c["roi"] = float(roi) if np.isfinite(roi) else 9999.0

        candidates.sort(key=lambda x: (x["roi"], x["expected_mdi_reduction"]), reverse=True)
        for c in candidates[: config.max_actions]:
            rows.append(
                {
                    "supplier": supplier,
                    "mdi_score": round(mdi, 2),
                    "action": c["action"],
                    "estimated_cost_usd": int(c["estimated_cost_usd"]),
                    "expected_mdi_reduction": round(float(c["expected_mdi_reduction"]), 1),
                    "roi": round(float(c["roi"]), 2),
                }
            )

    return pd.DataFrame(rows)

