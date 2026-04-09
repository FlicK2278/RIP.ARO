# RIP.ARO - Quick Start Guide

## 🚀 Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Data
```bash
python data/synthetic_generator.py
```
✓ Creates `data/sample_data.csv` with 5 suppliers over 90 days
✓ Disruption injected on Day 50 in Supplier_B

### 3. Run Analysis
```bash
python analyze.py
```
✓ Runs entire pipeline end-to-end
✓ Outputs: Risk summary + recommendations
✓ Saves results to `data/` folder

### 4. Launch Dashboard
```bash
streamlit run dashboard/app.py
```
✓ Opens interactive dashboard at http://localhost:8501
✓ Shows real-time risk scores and recommendations

---

## 📊 What You'll See

### In Terminal (analyze.py)
```
60%] Computing baselines and deviation scores...
✓ Baseline period: first 30 days
✓ Computed deviation scores for all metrics

🔴 Supplier_B: MDI=67.3 | Status=RAPID_DRIFT | TDV=72.4
🟡 Supplier_A: MDI=28.1 | Status=SLOW_DRIFT | TDV=15.2
🟢 Supplier_C: MDI=12.5 | Status=STABLE | TDV=8.3
```

### In Dashboard
- **📊 Overview tab** → All suppliers ranked by risk (bar chart)
- **🔍 Deep Dive tab** → Select supplier, see detailed metrics
- **⚡ Actions tab** → Recommended interventions ranked by ROI
- **📈 Metrics tab** → Reference guide for all metrics

---

## 📁 Project Structure

```
driftguard-ai/
├── analyze.py                    ← Main entry point (run this!)
├── requirements.txt
├── README.md
│
├── data/
│   ├── synthetic_generator.py   ← Creates demo data
│   └── sample_data.csv          ← Generated data
│
├── pipeline/                    ← Feature extraction & anomaly detection
│   ├── feature_extractor.py     ← Compute rolling features
│   ├── baseline_engine.py       ← Behavioral baselines
│   └── anomaly_detector.py      ← Isolation Forest
│
├── risk_engine/                 ← Core ML models
│   ├── temporal_drift.py        ← TDV calculation ⭐ (CORE INNOVATION)
│   ├── mdi_engine.py            ← Combined risk score
│   └── action_recommender.py    ← Interventions + ROI
│
└── dashboard/
    └── app.py                   ← Streamlit visualization
```

---

## 🎯 Pipeline Flow

```
Raw Data (5 suppliers × 90 days)
    ↓
[Feature Extractor] → 28 features (rolling means, trends, volatility)
    ↓
[Baseline Engine] → Compute "normal" behavior (first 30 days)
    ↓
[Anomaly Detector] → Identify individual anomalies
    ↓
[Temporal Drift] ⭐ → Detect TRENDING degradation (TDV score)
    ↓
[MDI Engine] → Combine: 40% deviation + 40% TDV + 20% anomalies
    ↓
[Action Recommender] → Suggest interventions ranked by ROI
    ↓
[Dashboard] → Interactive visualization
```

---

## 🔬 Understanding the Results

### MDI Score (0-100)
- **0-20:** STABLE (normal operations)
- **20-35:** SLOW_DRIFT (monitor)
- **35-50:** MODERATE_DRIFT (take precautions)
- **50-70:** RAPID_DRIFT (urgent action needed)
- **70+:** CRITICAL (emergency measures)

### Example: Supplier_B at Day 70
```
MDI Score: 67.3 (RAPID_DRIFT)
├─ Baseline Deviation: +2.1σ (40% weight)
├─ Temporal Drift Velocity: 72.4 (40% weight) ⭐ KEY SIGNAL
└─ Recent Anomalies: 35% (20% weight)

Why TDV matters:
  • Delivery time increasing 0.18 days/week
  • On-time rate dropping 2.1%/week
  • System is TRENDING toward failure, not just anomalous today
```

### Actions Recommended
```
1. Shift 50% orders to alternative supplier
   Cost: $8K | Risk Reduction: 60% | ROI: 6.5x ✓

2. Increase buffer stock by 25%
   Cost: $12K | Risk Reduction: 45% | ROI: 2.8x ✓

3. Executive engagement with supplier
   Cost: $2K | Risk Reduction: 30% | ROI: 14.0x ✓✓ BEST ROI
```

---

## 🧑‍💻 For Your Team (Days 3+)

Once you've confirmed the pipeline works:

### Person A: Extend Feature Engineering
- Add new metrics (e.g., cost per unit, quality scores)
- Implement seasonal adjustments
- Experiment with different window sizes

### Person B: Polish Dashboard
- Add more visualizations (heatmaps, correlation matrices)
- Implement real-time data refresh
- Add supplier comparison mode

### Person C: Risk Engine Enhancements
- Implement Risk Propagation Index (multi-supplier dependencies)
- Add supplier relationship mapping
- Develop "what-if" scenario analysis

---

## 🐛 Troubleshooting

### "ModuleNotFoundError: No module named 'pandas'"
```bash
pip install -r requirements.txt
```

### "No such file or directory: data/sample_data.csv"
```bash
python data/synthetic_generator.py
```

### Dashboard doesn't load
```bash
# Kill any existing Streamlit process
pkill streamlit

# Restart
streamlit run dashboard/app.py
```

---

## 📝 Next Steps

1. **Day 1-2:** Run `python analyze.py` ✓ (this file)
2. **Day 2:** Run `streamlit run dashboard/app.py` ✓ (see it visually)
3. **Day 3+:** Team divides: one per role (A, B, C)
4. **Day 6:** Have interactive dashboard with all tabs working
5. **Day 8-9:** Polish + rehearsal

---

## 🚢 Ready to Deploy?

When you're ready for the hackathon presentation:

```bash
# 1. Make sure everything works
python analyze.py
streamlit run dashboard/app.py

# 2. Commit to GitHub
git add .
git commit -m "RIP.ARO MVP ready for demo"
git push origin main

# 3. Deploy dashboard (free on Streamlit Cloud)
# Go to https://share.streamlit.io and connect your GitHub repo
```

---

## 💡 Key Insights

**Why RIP.ARO Wins:**

1. **Novel Metric (TDV)** - Most supply chain tools detect anomalies. We detect DRIFT.
2. **Explainable** - Judges see exactly WHY risk is increasing
3. **Actionable** - Not just "Supplier B is bad" but "Do X, saves Y, costs Z"
4. **Realistic** - Uses data companies already have (no APIs, no integrations)
5. **Hackathon-Ready** - 9 days with 30-45 min/day per person

---

**Questions? Reach out to team lead or check README.md**

Good luck! 🛡️
