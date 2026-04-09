from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from data.synthetic_generator import SyntheticConfig, generate_synthetic_data
from pipeline.anomaly_detector import detect_anomalies
from pipeline.baseline_engine import add_baseline_deviation_scores, compute_baseline_stats
from pipeline.feature_extractor import extract_features
from risk_engine.action_recommender import recommend_actions_for_latest
from risk_engine.mdi_engine import compute_mdi_scores
from risk_engine.risk_propagation import downstream_impacts_for_supplier
from risk_engine.risk_propagation import compute_rpi_scores
from risk_engine.temporal_drift import compute_tdv_scores


METRICS = ["delivery_time_days", "on_time_rate", "partial_shipments_rate", "latency_ms"]


def ensure_demo_data(csv_path: Path, deps_path: Path, days: int = 90, seed: int = 42) -> None:
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    deps_path.parent.mkdir(parents=True, exist_ok=True)

    if csv_path.exists() and deps_path.exists():
        return

    config = SyntheticConfig(days=days, seed=seed)
    df = generate_synthetic_data(config)
    df.to_csv(csv_path, index=False)

    # Keep dependency graph generation consistent with synthetic_generator defaults.
    from data.synthetic_generator import _generate_dependencies  # noqa: PLC0415

    deps = _generate_dependencies(list(config.suppliers))
    deps_path.write_text(json.dumps(deps, indent=2), encoding="utf-8")


def run_pipeline(
    input_csv: Path,
    deps_path: Path,
    out_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    df = pd.read_csv(input_csv)

    df = extract_features(df, metrics=METRICS)

    baseline_stats = compute_baseline_stats(df, metrics=METRICS)
    df = add_baseline_deviation_scores(df, baseline_stats=baseline_stats, metrics=METRICS)

    # Anomaly model uses only derived micro-signal features (not the raw labels).
    feature_cols = [
        c
        for c in df.columns
        if any(
            token in c
            for token in (
                "_mean_",
                "_std_",
                "_delta_",
                "_mean_7d_minus_14d",
                "_diff_1d",
            )
        )
    ]
    df = detect_anomalies(df, feature_cols=feature_cols)

    df = compute_tdv_scores(df, metrics=METRICS, baseline_stats=baseline_stats)
    df = compute_mdi_scores(df, metrics=METRICS, baseline_stats=baseline_stats)
    df = compute_rpi_scores(df, deps_path=deps_path)

    df["date"] = pd.to_datetime(df["date"]).dt.date.astype(str)

    latest = (
        df.sort_values(["supplier", "date"])
        .groupby("supplier", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )
    latest = latest.sort_values("mdi_score", ascending=False).reset_index(drop=True)

    impacts = []
    for _, r in latest.iterrows():
        supplier = str(r["supplier"])
        mdi = float(r["mdi_score"])
        impacts.append(
            {
                "supplier": supplier,
                "downstream_impacts": json.dumps(
                    downstream_impacts_for_supplier(supplier, mdi_score=mdi, deps_path=deps_path),
                    indent=None,
                ),
            }
        )
    impacts_df = pd.DataFrame(impacts)
    latest = latest.merge(impacts_df, on="supplier", how="left")

    actions = recommend_actions_for_latest(latest)

    out_dir.mkdir(parents=True, exist_ok=True)
    daily_path = out_dir / "risk_daily.csv"
    latest_path = out_dir / "risk_latest.csv"
    actions_path = out_dir / "actions_latest.csv"

    df.to_csv(daily_path, index=False)
    latest.to_csv(latest_path, index=False)
    actions.to_csv(actions_path, index=False)

    return df, latest, actions


def main() -> None:
    parser = argparse.ArgumentParser(description="Run RIP.ARO end-to-end pipeline.")
    parser.add_argument("--input-csv", default=str(Path("data") / "sample_data.csv"))
    parser.add_argument("--deps", default=str(Path("data") / "dependencies.json"))
    parser.add_argument("--out-dir", default=str(Path("data")))
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    input_csv = Path(args.input_csv)
    deps_path = Path(args.deps)
    out_dir = Path(args.out_dir)

    ensure_demo_data(input_csv, deps_path, days=args.days, seed=args.seed)

    _, latest, _ = run_pipeline(input_csv=input_csv, deps_path=deps_path, out_dir=out_dir)

    report_date = str(latest["date"].iloc[0]) if not latest.empty else "N/A"
    print(f"\n[RIP.ARO] Risk Overview (latest = {report_date})")
    for _, r in latest.iterrows():
        print(
            f"- {r['supplier']}: MDI={float(r['mdi_score']):.1f} | "
            f"Status={r['mdi_status']} | TDV={float(r['tdv_score']):.1f} | "
            f"Deviation={float(r['baseline_deviation_score']):.1f} | RPI={float(r['rpi_score']):.1f}"
        )

    print("\n[RIP.ARO] Wrote outputs:")
    print(f"- {out_dir / 'risk_daily.csv'}")
    print(f"- {out_dir / 'risk_latest.csv'}")
    print(f"- {out_dir / 'actions_latest.csv'}")


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()

