<<<<<<< HEAD
# RIP.ARO
=======
# RIP.ARO — Operational Drift Intelligence for Supply Chains

RIP.ARO detects **operational drift** (subtle week-over-week degradation) in supplier performance before it becomes a disruption.

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate synthetic data (90 days × 5 suppliers)
python data/synthetic_generator.py

# 3. Run the full pipeline (writes outputs into data/)
python analyze.py

# 4. Launch dashboard
streamlit run dashboard/app.py
```

If you already have your repo cloned, run the commands from the repo root.

## What is RIP.ARO?

**Problem:** Supply chain disruptions rarely happen “suddenly” — systems drift first.

**Solution:** RIP.ARO detects these drift patterns early by combining:
- **TDV (Temporal Drift Velocity):** how fast metrics are getting worse (trend velocity)
- **MDI (Micro-Disruption Index, 0–100):** 40% baseline deviation + 40% TDV + 20% hybrid (anomaly rate + consistency)
- **RPI (Risk Propagation Index):** how much risk cascades to downstream suppliers

## Architecture

```
data/
  ├── synthetic_generator.py     -> Creates demo data with drift starting Day 50 (Supplier_B)
  ├── sample_data.csv            -> Generated raw logs
  └── dependencies.json          -> Generated supplier dependency graph (for RPI)

pipeline/
  ├── feature_extractor.py       -> Rolling micro-signal features
  ├── baseline_engine.py         -> Baseline stats + deviation scoring
  └── anomaly_detector.py        -> Isolation Forest anomalies

risk_engine/
  ├── temporal_drift.py          -> TDV calculation (core innovation)
  ├── mdi_engine.py              -> MDI + status classification
  ├── risk_propagation.py        -> RPI cascade computation
  └── action_recommender.py      -> Actions ranked by ROI

dashboard/
  └── app.py                     -> Streamlit app (Overview / Deep Dive / Actions)

analyze.py                       -> Main pipeline entrypoint
```

## Demo Story (3 minutes)

1. Run `python analyze.py` and note Supplier_B’s rising TDV/MDI after Day 50.
2. Run `streamlit run dashboard/app.py` and use:
   - **Risk Overview** to rank suppliers by MDI
   - **Supplier Deep Dive** to show the drift trend + anomaly markers
   - **Action Recommender** to show mitigation actions + ROI, plus cascade risk (RPI)
>>>>>>> 7c10157 (FIRST PUSH)
