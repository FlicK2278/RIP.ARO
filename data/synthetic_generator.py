from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class SyntheticConfig:
    start_date: str = "2026-01-01"
    days: int = 90
    suppliers: tuple[str, ...] = ("Supplier_A", "Supplier_B", "Supplier_C", "Supplier_D", "Supplier_E")
    seed: int = 42


def _generate_dependencies(suppliers: list[str]) -> dict:
    # Deterministic, demo-friendly cascade structure.
    edges = [
        {"from": "Supplier_A", "to": "Supplier_B", "weight": 0.2},
        {"from": "Supplier_B", "to": "Supplier_C", "weight": 0.5},
        {"from": "Supplier_B", "to": "Supplier_D", "weight": 0.3},
        {"from": "Supplier_C", "to": "Supplier_E", "weight": 0.4},
    ]
    edges = [e for e in edges if e["from"] in suppliers and e["to"] in suppliers]
    return {"nodes": suppliers, "edges": edges, "version": 1}


def generate_synthetic_data(config: SyntheticConfig) -> pd.DataFrame:
    rng = np.random.default_rng(config.seed)

    dates = pd.date_range(config.start_date, periods=config.days, freq="D")
    suppliers = list(config.suppliers)

    base = {
        "delivery_time_days": 7.2,
        "on_time_rate": 0.955,
        "partial_shipments_rate": 0.02,
        "latency_ms": 150.0,
    }

    supplier_offsets = {
        "Supplier_A": {"delivery_time_days": 0.0, "on_time_rate": 0.0, "partial_shipments_rate": 0.0, "latency_ms": 0.0},
        "Supplier_B": {"delivery_time_days": -0.1, "on_time_rate": 0.005, "partial_shipments_rate": -0.002, "latency_ms": 2.0},
        "Supplier_C": {"delivery_time_days": 0.1, "on_time_rate": -0.002, "partial_shipments_rate": 0.003, "latency_ms": -1.0},
        "Supplier_D": {"delivery_time_days": 0.2, "on_time_rate": -0.006, "partial_shipments_rate": 0.004, "latency_ms": 4.0},
        "Supplier_E": {"delivery_time_days": -0.05, "on_time_rate": 0.0, "partial_shipments_rate": 0.001, "latency_ms": -3.0},
    }

    noise_std = {
        "delivery_time_days": 0.18,
        "on_time_rate": 0.008,
        "partial_shipments_rate": 0.006,
        "latency_ms": 7.0,
    }

    rows: list[dict] = []

    for supplier in suppliers:
        offsets = supplier_offsets.get(supplier, {k: 0.0 for k in base})
        for day_idx, day in enumerate(dates, start=1):
            drift_day = max(0, day_idx - 50)

            delivery_time = base["delivery_time_days"] + offsets["delivery_time_days"]
            on_time = base["on_time_rate"] + offsets["on_time_rate"]
            partial_rate = base["partial_shipments_rate"] + offsets["partial_shipments_rate"]
            latency = base["latency_ms"] + offsets["latency_ms"]

            if supplier == "Supplier_B" and drift_day > 0:
                # Subtle, smooth drift (the "winning" demo signal).
                delivery_time += 0.03 * drift_day
                latency += 1.2 * drift_day
                on_time -= 0.0015 * drift_day
                partial_rate += 0.0008 * drift_day

            # Occasional point anomalies to make Isolation Forest meaningful.
            if rng.random() < 0.03:
                delivery_time += rng.uniform(0.6, 1.4)
                latency += rng.uniform(20, 60)
                on_time -= rng.uniform(0.01, 0.03)
                partial_rate += rng.uniform(0.01, 0.03)

            delivery_time += rng.normal(0.0, noise_std["delivery_time_days"])
            latency += rng.normal(0.0, noise_std["latency_ms"])
            on_time += rng.normal(0.0, noise_std["on_time_rate"])
            partial_rate += rng.normal(0.0, noise_std["partial_shipments_rate"])

            on_time = float(np.clip(on_time, 0.75, 0.995))
            partial_rate = float(np.clip(partial_rate, 0.0, 0.25))
            delivery_time = float(np.clip(delivery_time, 3.0, 20.0))
            latency = float(np.clip(latency, 50.0, 600.0))

            rows.append(
                {
                    "date": day.date().isoformat(),
                    "supplier": supplier,
                    "delivery_time_days": round(delivery_time, 3),
                    "on_time_rate": round(on_time, 4),
                    "partial_shipments_rate": round(partial_rate, 4),
                    "latency_ms": round(latency, 2),
                }
            )

    df = pd.DataFrame(rows).sort_values(["supplier", "date"]).reset_index(drop=True)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic supplier logs for RIP.ARO.")
    parser.add_argument("--out-csv", default=str(Path("data") / "sample_data.csv"))
    parser.add_argument("--out-deps", default=str(Path("data") / "dependencies.json"))
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    out_csv = Path(args.out_csv)
    out_deps = Path(args.out_deps)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out_deps.parent.mkdir(parents=True, exist_ok=True)

    config = SyntheticConfig(days=args.days, seed=args.seed)
    df = generate_synthetic_data(config)
    df.to_csv(out_csv, index=False)

    deps = _generate_dependencies(list(config.suppliers))
    out_deps.write_text(json.dumps(deps, indent=2), encoding="utf-8")

    print(f"[RIP.ARO] Wrote synthetic logs: {out_csv} ({len(df)} rows)")
    print(f"[RIP.ARO] Wrote dependency graph: {out_deps} ({len(deps['edges'])} edges)")


if __name__ == "__main__":
    main()

