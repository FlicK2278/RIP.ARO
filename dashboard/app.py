from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import analyze
from risk_engine.risk_propagation import downstream_impacts_for_supplier


DATA_DIR = Path("data")
RISK_DAILY_CSV = DATA_DIR / "risk_daily.csv"
RISK_LATEST_CSV = DATA_DIR / "risk_latest.csv"
ACTIONS_LATEST_CSV = DATA_DIR / "actions_latest.csv"
DEPS_JSON = DATA_DIR / "dependencies.json"
SAMPLE_DATA_CSV = DATA_DIR / "sample_data.csv"


STATUS_COLORS = {
    "Stable": "#2ca02c",
    "Drift": "#ffbf00",
    "Micro-Disruption": "#ff7f0e",
    "High Risk": "#d62728",
    "Critical": "#7f0000",
}


@st.cache_data(show_spinner=False)
def _load_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def _ensure_artifacts() -> None:
    if RISK_DAILY_CSV.exists() and RISK_LATEST_CSV.exists() and ACTIONS_LATEST_CSV.exists():
        return
    analyze.ensure_demo_data(SAMPLE_DATA_CSV, DEPS_JSON)
    analyze.run_pipeline(input_csv=SAMPLE_DATA_CSV, deps_path=DEPS_JSON, out_dir=DATA_DIR)


def _status_color(status: str) -> str:
    return STATUS_COLORS.get(status, "#808080")


def main() -> None:
    st.set_page_config(page_title="RIP.ARO Dashboard", layout="wide")
    st.title("RIP.ARO — Operational Drift Intelligence")
    st.caption("Detects supplier drift early using TDV + MDI, and quantifies cascade risk via RPI.")

    c1, c2 = st.columns([1, 4])
    with c1:
        if st.button("Recompute Pipeline", use_container_width=True):
            analyze.ensure_demo_data(SAMPLE_DATA_CSV, DEPS_JSON)
            analyze.run_pipeline(input_csv=SAMPLE_DATA_CSV, deps_path=DEPS_JSON, out_dir=DATA_DIR)
            st.cache_data.clear()
            st.success("Recomputed. Reloaded artifacts.")
    with c2:
        st.write(
            "Artifacts: `data/risk_daily.csv`, `data/risk_latest.csv`, `data/actions_latest.csv` "
            "(auto-generated on first run)."
        )

    _ensure_artifacts()

    daily = _load_csv(RISK_DAILY_CSV)
    latest = _load_csv(RISK_LATEST_CSV)
    actions = _load_csv(ACTIONS_LATEST_CSV)

    tabs = st.tabs(["Risk Overview", "Supplier Deep Dive", "Action Recommender"])

    with tabs[0]:
        st.subheader("Risk Overview")

        latest_view = latest.sort_values("mdi_score", ascending=False).copy()
        latest_view["status_color"] = latest_view["mdi_status"].map(_status_color)

        fig = px.bar(
            latest_view,
            x="supplier",
            y="mdi_score",
            color="mdi_status",
            color_discrete_map=STATUS_COLORS,
            hover_data=["tdv_score", "baseline_deviation_score", "hybrid_score", "rpi_score"],
            title="Suppliers Ranked by MDI (Latest Day)",
        )
        fig.update_layout(yaxis_title="MDI (0–100)", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

        cols = [
            "supplier",
            "mdi_score",
            "mdi_status",
            "tdv_score",
            "baseline_deviation_score",
            "hybrid_score",
            "rpi_score",
        ]
        st.dataframe(latest_view[cols], use_container_width=True, hide_index=True)

        st.download_button(
            "Download Latest Risk CSV",
            data=latest_view[cols].to_csv(index=False).encode("utf-8"),
            file_name="rip_aro_risk_latest.csv",
            mime="text/csv",
        )

    with tabs[1]:
        st.subheader("Supplier Deep Dive")

        suppliers = latest["supplier"].tolist()
        selected = st.selectbox("Supplier", suppliers, index=0)

        g = daily[daily["supplier"] == selected].copy()
        g["date"] = pd.to_datetime(g["date"])
        g = g.sort_values("date")

        top_metrics = st.columns(4)
        last = g.tail(1).iloc[0]
        top_metrics[0].metric("MDI", f"{float(last['mdi_score']):.1f}", delta=last["mdi_status"])
        top_metrics[1].metric("TDV", f"{float(last['tdv_score']):.1f}")
        top_metrics[2].metric("Deviation", f"{float(last['baseline_deviation_score']):.1f}")
        top_metrics[3].metric("RPI", f"{float(last['rpi_score']):.1f}")

        fig2 = px.line(
            g,
            x="date",
            y=["mdi_score", "tdv_score", "baseline_deviation_score", "hybrid_score"],
            title="Risk Signals Over Time",
        )
        fig2.update_layout(yaxis_title="Score (0–100)", legend_title_text="Signal")
        st.plotly_chart(fig2, use_container_width=True)

        if "is_anomaly" in g.columns:
            anomaly_points = g[g["is_anomaly"] == True]  # noqa: E712
            st.caption(f"Anomalies flagged (Isolation Forest): {len(anomaly_points)} days")

        tdv_cols = [c for c in g.columns if c.startswith("tdv_") and c != "tdv_score"]
        if tdv_cols:
            tdv_latest = g.tail(1)[tdv_cols].T.reset_index()
            tdv_latest.columns = ["metric", "tdv_component"]
            tdv_latest["metric"] = tdv_latest["metric"].str.replace("tdv_", "", regex=False)
            fig3 = px.bar(tdv_latest, x="metric", y="tdv_component", title="TDV Breakdown by Metric (Latest)")
            fig3.update_layout(yaxis_title="TDV Component (0–100)", xaxis_title="")
            st.plotly_chart(fig3, use_container_width=True)

        st.subheader("Downstream Impact (RPI Explainability)")

        selected = st.selectbox("Supplier", latest["supplier"].tolist(), index=0)

        if selected is not None:
            impacts = downstream_impacts_for_supplier(
                supplier=selected,
                mdi_score=float(last["mdi_score"]),
                deps_path=DEPS_JSON,
            )
            if impacts:
                st.dataframe(pd.DataFrame(impacts), use_container_width=True, hide_index=True)
            else:
                st.info("No downstream dependencies found for this supplier in `data/dependencies.json`.")
        else:
            st.info("No supplier selected.")

    with tabs[2]:
        st.subheader("Action Recommender")

        selected = st.selectbox("Supplier (Actions)", latest["supplier"].tolist(), index=0)
        act = actions[actions["supplier"] == selected].copy()

        if act.empty:
            st.info("No actions available. Recompute pipeline.")
        else:
            st.dataframe(
                act[["action", "estimated_cost_usd", "expected_mdi_reduction", "roi"]],
                use_container_width=True,
                hide_index=True,
            )

        st.download_button(
            "Download Actions CSV",
            data=actions.to_csv(index=False).encode("utf-8"),
            file_name="rip_aro_actions_latest.csv",
            mime="text/csv",
        )


if __name__ == "__main__":
    main()
