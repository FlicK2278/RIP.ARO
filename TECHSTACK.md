# RIP.ARO - Technical Stack & Architecture

**Version:** 1.0  
**Date:** April 9, 2026  
**Status:** FINALIZED  
**Python Version:** 3.9+  
**Total Dependencies:** 8 core packages

---

## 1. EXECUTIVE SUMMARY

RIP.ARO uses a **lightweight, battle-tested tech stack** optimized for rapid development and ease of understanding. No frameworks, no cloud dependencies, no infrastructure overhead.

**Philosophy:** Use the best-in-class library for each job. No over-engineering.

### Quick Reference

```
DATA PROCESSING  → Pandas 2.0+ (dataframes, time series)
NUMERICAL MATH   → NumPy 1.24+ (arrays, linear algebra)
ML MODELS        → Scikit-learn 1.3+ (Isolation Forest, regression)
VISUALIZATION    → Plotly 5.17+ (interactive charts)
DASHBOARDS       → Streamlit 1.28+ (web UI, no frontend coding)
VERSION CONTROL  → Git + GitHub (open-source repo)
DEPLOYMENT       → Streamlit Cloud (free, auto-deploy from GitHub)
```

**Total Setup Time:** 5 minutes  
**Learning Curve:** 1 day per module  
**Production Ready:** Yes

---

## 2. CORE DEPENDENCIES

### 2.1 Data Processing: Pandas 2.0.3

**Why Pandas:**
- Industry standard for time-series data in Python
- Rolling window operations (exactly what we need)
- Group-by semantics (one model per supplier)
- CSV I/O built-in
- Fast (C backend)

**Usage in RIP.ARO:**
```python
import pandas as pd

# Feature extraction
df['delivery_time_mean_7d'] = df['delivery_time'].rolling(window=7).mean()

# Baseline computation
baseline = df[df['date'] < '2026-01-31'].groupby('supplier')['metric'].agg(['mean', 'std'])

# Time-series operations
df.sort_values('date').groupby('supplier').apply(compute_features)
```

**Alternatives Considered:**
- ❌ **Polars** - Faster, but less mature ecosystem (no Streamlit support yet)
- ❌ **DuckDB** - Overkill for 450 rows
- ❌ **PySpark** - Designed for 100GB+, we have MB

**Version Pinning:** 2.0.3 (stable, no breaking changes to 2.0.2)

---

### 2.2 Numerical Computing: NumPy 1.24.3

**Why NumPy:**
- Foundation for all numerical operations
- Linear regression (for TDV calculation)
- z-score normalization
- Array slicing/masking
- 10x faster than pure Python

**Usage in RIP.ARO:**
```python
import numpy as np

# Linear regression for trend
slope, intercept = np.polyfit(x=days, y=metrics, deg=1)

# Normalization
z_scores = (values - mean) / std

# Vectorized operations
deviations = np.abs(values - baseline_mean) / baseline_std
```

**Why Not:**
- ❌ TensorFlow/PyTorch - Overkill for ML (also 200MB downloads)
- ❌ JAX - Great for research, immature for production

---

### 2.3 Machine Learning: Scikit-learn 1.3.0

**Why Scikit-learn:**
- Best anomaly detection for tabular data (Isolation Forest)
- No hyperparameter tuning needed (uses sensible defaults)
- Interpretable (unlike deep learning)
- Mature, battle-tested, >10 years in production
- Fast on small datasets

**Usage in RIP.ARO:**
```python
from sklearn.ensemble import IsolationForest

# Train one model per supplier
model = IsolationForest(contamination=0.1, random_state=42)
model.fit(features_matrix)

# Predict
predictions = model.predict(X)  # -1 (anomaly), 1 (normal)
scores = model.score_samples(X)  # -1 (worst) to 1 (best)
```

**Why Isolation Forest (Not Alternatives):**

| Algorithm | Pros | Cons | Use Case |
|-----------|------|------|----------|
| **Isolation Forest** | ✅ Fast, ✅ No tuning, ✅ Scalable | - | **We use this** |
| Local Outlier Factor | Good for density | Slow on high dims | Post-hackathon |
| Autoencoders | Powerful | Requires tuning, overfits | Post-hackathon |
| Clustering (KMeans) | Simple | Doesn't detect anomalies well | No |
| Statistical (Mahalanobis) | Interpretable | Assumes normality | No |

---

### 2.4 Statistical Analysis: SciPy 1.11.2

**Why SciPy:**
- Linear regression for TDV (stats.linregress)
- Z-score computation
- Statistical hypothesis testing (future)

**Usage in RIP.ARO:**
```python
from scipy import stats

# Linear regression
slope, intercept, r_value, p_value, std_err = stats.linregress(x, y)

# TDV is slope * 7 (convert daily to weekly)
weekly_degradation = slope * 7
```

**Alternatives:**
- ❌ NumPy's polyfit - Less info (slope only, no p-value)
- ✅ Pandas doesn't have linregress (use scipy)

---

### 2.5 Visualization: Plotly 5.17.0

**Why Plotly:**
- Interactive charts (judges can hover, zoom, click)
- Responsive design (works on mobile + desktop)
- Beautiful defaults (no CSS needed)
- Webgl mode for 10K+ points (we don't need it, but nice to have)
- Dashboard-ready (Streamlit integrates seamlessly)

**Usage in RIP.ARO:**
```python
import plotly.express as px
import plotly.graph_objects as go

# Bar chart
fig = px.bar(summary, x='supplier', y='mdi_score', color='status')

# Line chart with threshold
fig = px.line(supplier_data, x='date', y='mdi_score')
fig.add_hline(y=50, line_dash="dash", annotation_text="CRITICAL")

# Advanced: custom annotations
fig.add_annotation(x='2026-02-19', y=67, text='Disruption detected')
```

**Why Not Matplotlib:**
- ❌ Static (judges can't interact)
- ❌ Ugly by default (requires tweaking)
- ❌ No tooltip support

---

### 2.6 Dashboard: Streamlit 1.28.1

**Why Streamlit:**
- Zero frontend code (Python → HTML/JS auto)
- Built-in widgets (selectbox, slider, dataframe)
- Interactive recomputation (changes trigger pipeline re-run)
- Instant deployment (Streamlit Cloud, free tier)
- Judges love it (looks professional)

**Usage in RIP.ARO:**
```python
import streamlit as st

st.title("RIP.ARO Dashboard")
st.metric("Risk Level", "RAPID_DRIFT", delta="+5")

supplier = st.selectbox("Select Supplier", suppliers)
st.plotly_chart(fig, use_container_width=True)

tab1, tab2, tab3 = st.tabs(["Overview", "Deep Dive", "Actions"])
with tab1:
    st.write("Summary view here")
```

**Why Not Alternatives:**

| Framework | Pros | Cons | For Hackathon |
|-----------|------|------|---|
| **Streamlit** | ✅ Fastest to build | Opinionated layout | **We use this** |
| Flask + React | Customizable | 3x dev time | Too slow |
| Django | Scalable | Massive boilerplate | Way overkill |
| Jupyter | Easy | Doesn't deploy well | Looks unprofessional |
| Dash | Flexible | More verbose than Streamlit | Slower to code |

---

## 3. DEVELOPMENT DEPENDENCIES

### Requirements.txt (Full)

```txt
# Core Data Processing
pandas==2.0.3
numpy==1.24.3

# Machine Learning
scikit-learn==1.3.0
scipy==1.11.2

# Visualization
plotly==5.17.0
matplotlib==3.7.2          # Fallback/simple plots

# Dashboard
streamlit==1.28.1

# Utilities
python-dateutil==2.8.2     # Date parsing
```

**Total Size:** ~150MB (virtual environment)  
**Download Time:** 2-5 minutes (depends on internet)  
**Installation:** `pip install -r requirements.txt`

---

## 4. VERSION COMPATIBILITY MATRIX

| Python | Pandas | NumPy | Scikit-learn | Streamlit | Plotly | Status |
|--------|--------|-------|--------------|-----------|--------|--------|
| **3.9** | 2.0.3 | 1.24.3 | 1.3.0 | 1.28.1 | 5.17.0 | ✅ Tested |
| **3.10** | 2.0.3 | 1.24.3 | 1.3.0 | 1.28.1 | 5.17.0 | ✅ Should work |
| **3.11** | 2.0.3 | 1.24.3 | 1.3.0 | 1.28.1 | 5.17.0 | ✅ Should work |
| **3.12** | Latest | Latest | Latest | Latest | Latest | ⚠️ Future |

**Recommendation:** Use Python 3.9 or 3.10 (most stable)

---

## 5. PROJECT STRUCTURE & ORGANIZATION

### Folder Layout

```
driftguard-ai/
│
├── 📄 README.md                   # Product overview
├── 📄 PRD.md                      # Product requirements
├── 📄 TECHSTACK.md                # This file
├── 📄 QUICKSTART.md               # Setup instructions
├── 📄 requirements.txt            # Pip dependencies
├── 📄 .gitignore                  # Git ignore rules
│
├── 📊 analyze.py                  # MAIN ENTRY POINT (orchestrator)
│
├── 📁 data/
│   ├── __init__.py
│   └── synthetic_generator.py     # Creates demo data
│
├── 📁 pipeline/                   # Feature extraction & anomaly detection
│   ├── __init__.py
│   ├── feature_extractor.py       # Rolling features (7-day windows)
│   ├── baseline_engine.py         # Behavioral baselines + deviations
│   └── anomaly_detector.py        # Isolation Forest model
│
├── 📁 risk_engine/                # Core risk models
│   ├── __init__.py
│   ├── temporal_drift.py          # TDV calculation ⭐
│   ├── mdi_engine.py              # Combined MDI score
│   └── action_recommender.py      # Action recommendations + ROI
│
└── 📁 dashboard/                  # Streamlit application
    ├── __init__.py
    └── app.py                     # 4-tab interactive UI
```

### Dependency Graph

```
Raw CSV
  ↓
┌─────────────────────────────┐
│ data/synthetic_generator.py │  (Creates demo data)
└─────────────────────────────┘
  ↓
┌─────────────────────────────┐
│ pipeline/feature_extractor  │  (28 features)
└─────────────────────────────┘
  ↓
┌──────────────────────────────────┐
│ pipeline/baseline_engine         │  (Deviation scores)
│ pipeline/anomaly_detector        │  (Anomaly flags)
└──────────────────────────────────┘
  ↓
┌──────────────────────────────────┐
│ risk_engine/temporal_drift.py   │  (TDV scores)
└──────────────────────────────────┘
  ↓
┌──────────────────────────────────┐
│ risk_engine/mdi_engine.py       │  (MDI combined)
│ risk_engine/action_recommender  │  (Actions + ROI)
└──────────────────────────────────┘
  ↓
┌──────────────────────────────────┐
│ analyze.py (orchestrator)        │  (Full pipeline)
│ dashboard/app.py (Streamlit)     │  (Interactive UI)
└──────────────────────────────────┘
```

---

## 6. CODING STANDARDS

### Python Version & Style

**Style Guide:** PEP 8 (with 100-char line limit for readability)

**Tools:**
- **Linting:** (Optional) `pylint` or `flake8`
- **Formatting:** (Optional) `black`
- **Type Hints:** Not required, but appreciated in docstrings

**Example Code:**

```python
"""
Module docstring: what this module does.
"""

import pandas as pd
import numpy as np
from typing import Tuple, List

class FeatureExtractor:
    """Extract time-series features from supply chain data."""
    
    def __init__(self, window_days: int = 7):
        """
        Initialize extractor.
        
        Args:
            window_days: Rolling window size in days (default 7)
        """
        self.window_days = window_days
    
    def extract(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract features for all suppliers.
        
        Args:
            df: Input dataframe with columns [date, supplier, metric1, metric2...]
        
        Returns:
            Dataframe with original + computed feature columns
        
        Example:
            >>> df = pd.read_csv('data.csv')
            >>> extractor = FeatureExtractor(window_days=7)
            >>> features = extractor.extract(df)
            >>> print(features.shape)
            (450, 32)  # 450 rows, 32 columns
        """
        df = df.copy()
        # Implementation here
        return df
```

### Docstring Format

Use Google-style docstrings (compatible with most tools):

```python
def compute_mdi(df: pd.DataFrame, weights: dict = None) -> pd.DataFrame:
    """
    Compute Micro-Disruption Index for all suppliers.
    
    The MDI combines three signals:
    - Baseline deviation (how far from normal): 40%
    - Temporal drift velocity (how fast degrading): 40%
    - Anomaly rate (recent anomalies): 20%
    
    Args:
        df: DataFrame with columns [overall_deviation, tdv_score, is_anomaly]
        weights: Optional weight override dict {'deviation': 0.4, 'tdv': 0.4, 'anomaly': 0.2}
    
    Returns:
        DataFrame with MDI scores (0-100) and classifications
    
    Raises:
        ValueError: If df is empty or missing required columns
    
    Example:
        >>> import pandas as pd
        >>> df = pd.DataFrame({
        ...     'overall_deviation': [0.5, 1.2, 2.1],
        ...     'tdv_score': [15.0, 35.0, 72.0],
        ...     'is_anomaly': [0, 1, 1]
        ... })
        >>> result = compute_mdi(df)
        >>> result['mdi_score'].tolist()
        [16.5, 48.3, 67.2]
    """
```

---

## 7. DATA FORMATS & SCHEMAS

### Input Data: CSV Format

**File:** `data/sample_data.csv`

**Columns:**

| Column | Type | Format | Example | Required |
|--------|------|--------|---------|----------|
| date | string | YYYY-MM-DD | 2026-01-01 | ✅ Yes |
| supplier | string | [A-Za-z0-9_] | Supplier_A | ✅ Yes |
| delivery_time_days | float | Positive number | 7.2 | ✅ Yes |
| on_time_rate | float | 0.0-1.0 | 0.95 | ✅ Yes |
| partial_shipments | float | 0.0-1.0 | 0.02 | ✅ Yes |
| latency_ms | float | Positive number | 145.3 | ✅ Yes |

**Example:**

```csv
date,supplier,delivery_time_days,on_time_rate,partial_shipments,latency_ms
2026-01-01,Supplier_A,7.2,0.95,0.02,145.3
2026-01-01,Supplier_B,7.1,0.96,0.01,152.1
2026-01-02,Supplier_A,7.15,0.94,0.03,148.2
...
2026-03-31,Supplier_B,8.8,0.72,0.08,320.5
```

### Output Data: Analysis Results

**File:** `data/analysis_results.csv`

**Columns:** Original + all computed metrics

| Column | Type | Range | Example |
|--------|------|-------|---------|
| date | datetime | [first, last] | 2026-01-01 |
| supplier | string | - | Supplier_A |
| mdi_score | float | 0-100 | 67.3 |
| mdi_status | string | {STABLE, SLOW_DRIFT, ...} | RAPID_DRIFT |
| tdv_score | float | 0-100 | 72.1 |
| overall_deviation | float | 0-3+ | 2.1 |
| is_anomaly | int | {0, 1} | 1 |

---

## 8. DEPLOYMENT STRATEGY

### Local Development

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/driftguard-ai.git
cd driftguard-ai

# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run analysis
python analyze.py

# Launch dashboard
streamlit run dashboard/app.py
```

**Local URL:** http://localhost:8501

### Streamlit Cloud Deployment (Free)

**Step 1:** Push to GitHub (already done)

**Step 2:** Go to https://share.streamlit.io

**Step 3:** Connect GitHub → select `driftguard-ai` repo → select `main` branch

**Step 4:** Select main file: `dashboard/app.py`

**Step 5:** Click "Deploy" → Done!

**Deployed URL:** `https://driftguard-ai.streamlit.app` (example)

**Pros:**
- ✅ Free (Streamlit Cloud free tier)
- ✅ Auto-updates on GitHub push
- ✅ HTTPS + SSL included
- ✅ Judges can access from anywhere

**Cons:**
- ⚠️ Rate limited (1GB/month for free tier)
- ⚠️ Sleeps after 1 hour inactivity

### Docker (Optional, Post-Hackathon)

**Dockerfile:**

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "dashboard/app.py"]
```

**Build & Run:**

```bash
docker build -t driftguard-ai .
docker run -p 8501:8501 driftguard-ai
```

---

## 9. MONITORING & LOGGING

### Logging Strategy

```python
import logging

logger = logging.getLogger(__name__)

# In your code
logger.info(f"Processing {len(df)} rows for {supplier}")
logger.warning(f"Baseline period too short: {baseline_days} days")
logger.error(f"Failed to compute TDV: {e}")
```

### Debug Mode

```python
# In analyze.py
if __name__ == '__main__':
    # Set verbose=True for detailed output
    results_df, summary_df, recommendations_df = run_analysis(verbose=True)
```

---

## 10. PERFORMANCE OPTIMIZATION

### Current Performance (Baseline)

| Task | Time | Rows | Suppliers |
|------|------|------|-----------|
| Feature extraction | < 1s | 450 | 5 |
| Baseline computation | < 0.5s | 450 | 5 |
| Anomaly detection | < 1s | 450 | 5 |
| TDV calculation | < 1s | 450 | 5 |
| MDI computation | < 0.5s | 450 | 5 |
| **Total pipeline** | **< 5s** | **450** | **5** |

### Scaling Expectations

| Task | 1000 rows, 10 suppliers | 10K rows, 100 suppliers |
|------|-------------------------|------------------------|
| Feature extraction | ~2s | ~20s |
| Full pipeline | ~10s | ~120s |

**No optimization needed for hackathon (450 rows).**

---

## 11. SECURITY & DATA PRIVACY

### Data Handling

- ✅ **Local-only** - No cloud storage, no APIs
- ✅ **In-memory** - Data processed in Python memory, not persisted to disk
- ✅ **CSV-based** - Plain text, easy to audit
- ✅ **No authentication** - Demo environment (no user logins)

### GitHub Security

- ✅ `.gitignore` prevents committing `data/*.csv` (synthetic data only)
- ✅ No API keys, secrets, or credentials in code
- ✅ Public repo (code visible, data not)

---

## 12. TESTING STRATEGY

### Manual Testing (Hackathon)

**Unit Tests:** None (too slow for hackathon)

**Integration Tests:** Daily smoke test

```bash
# Day 2 checkpoint
python analyze.py
# Expected: No errors, all 5 suppliers processed, MDI computed

# Day 5 checkpoint
streamlit run dashboard/app.py
# Expected: Dashboard loads, all tabs work, charts render

# Day 8 checkpoint
# Full pipeline run + 3-minute demo rehearsal
```

### Automated Testing (Post-Hackathon)

```python
# tests/test_mdi_engine.py
import pytest
from risk_engine.mdi_engine import MDIEngine

def test_mdi_score_range():
    """MDI scores should be between 0 and 100."""
    mdi_engine = MDIEngine()
    scores = mdi_engine.compute_mdi(df)['mdi_score']
    assert scores.min() >= 0
    assert scores.max() <= 100

def test_status_classification():
    """Status should match MDI score ranges."""
    # STABLE: 0-20, SLOW_DRIFT: 20-35, etc.
    pass
```

---

## 13. TECHNOLOGY DECISIONS & RATIONALE

### Decision: Why Pandas, Not SQL?

| Aspect | Pandas | SQL |
|--------|--------|-----|
| **Setup** | `pip install pandas` | PostgreSQL + setup |
| **Dev time** | Instant | 1 hour setup |
| **Querying** | `.query()` syntax | SQL syntax |
| **Scale** | Perfect for <100GB | Better for >1TB |
| **Hackathon** | ✅ Use this | ❌ Overkill |

### Decision: Why Streamlit, Not Flask?

| Aspect | Streamlit | Flask |
|--------|-----------|-------|
| **Time to build** | 2-3 hours | 8-10 hours |
| **Frontend coding** | None | HTML + CSS + JS |
| **Deployment** | 1 click | Heroku setup |
| **Reactivity** | Automatic | Manual + AJAX |
| **Hackathon** | ✅ Use this | ❌ Too slow |

### Decision: Why Isolation Forest, Not LSTM?

| Model | Training | Tuning | Interpretability | Data |
|-------|----------|--------|------------------|------|
| **Isolation Forest** | 0.1s | None | White-box | Any |
| LSTM | 30s | 4 hours | Black-box | Time-series only |
| K-means | 2s | Manual | Gray-box | Unlabeled only |
| **For hackathon:** | ✅ | ✅ | ✅ | ✅ |

---

## 14. FUTURE TECH UPGRADES (POST-HACKATHON)

### Post-MVP Enhancements

**Phase 2 (Month 2):**
- Add Risk Propagation Index (multi-supplier dependencies)
- PostgreSQL backend (instead of CSV)
- API integration (SAP, Salesforce read-only)
- Advanced seasonality detection

**Phase 3 (Month 3+):**
- REST API (FastAPI)
- Mobile app (React Native)
- Kubernetes deployment
- Advanced ML (LSTM, transformer-based anomaly detection)

### Technology Migration Path

```
Current (Hackathon)           Post-MVP              Production
─────────────────────────────────────────────────────────────
CSV                    →      PostgreSQL        →   Data warehouse
Pandas                 →      Pandas + SQL       →   Spark/Dask
Scikit-learn           →      Scikit-learn       →   MLflow
Streamlit              →      Streamlit + API    →   FastAPI + React
Local                  →      Streamlit Cloud    →   Kubernetes
```

---

## 15. ARCHITECTURE DIAGRAM

```
┌─────────────────────────────────────────────────────────────┐
│                   DRIFTGUARD AI ARCHITECTURE                │
└─────────────────────────────────────────────────────────────┘

INPUT LAYER:
    data/sample_data.csv (450 rows, 5 suppliers, 90 days)
         ↓
    synthetic_generator.py (creates disruption at Day 50)
    
FEATURE ENGINEERING LAYER:
    feature_extractor.py
         ├─ Rolling mean (7d, 14d)
         ├─ Volatility (std)
         └─ Trends (linear regression)
         ↓
    baseline_engine.py
         ├─ Baseline = first 30 days
         └─ Deviation scores
         ↓
    anomaly_detector.py
         └─ Isolation Forest (10% contamination)

RISK MODELING LAYER:
    temporal_drift.py ⭐ CORE
         └─ TDV = rate of degradation/week
         ↓
    mdi_engine.py
         ├─ 40% baseline deviation
         ├─ 40% TDV
         └─ 20% anomaly rate
         ↓
    action_recommender.py
         ├─ Rule-based actions
         ├─ Cost estimates
         └─ ROI calculations

OUTPUT LAYER:
    analyze.py
         ├─ CLI output (risk summary)
         └─ CSV exports
         ↓
    dashboard/app.py (Streamlit)
         ├─ Tab 1: Overview (bar chart)
         ├─ Tab 2: Deep Dive (time series)
         ├─ Tab 3: Actions (recommendations)
         └─ Tab 4: Metrics (reference)
```

---

## 16. TECHNOLOGY SUPPORT MATRIX

| Component | Supported Versions | EOL Date |
|-----------|-------------------|----------|
| Python | 3.9, 3.10, 3.11 | Python 3.9 EOL: Oct 2025 |
| Pandas | 2.0.x | Actively maintained |
| NumPy | 1.24.x | Actively maintained |
| Scikit-learn | 1.3.x | Actively maintained |
| Streamlit | 1.28.x | Monthly updates |
| Plotly | 5.17.x | Actively maintained |

**Recommendation:** Stick with pinned versions (in requirements.txt) until post-hackathon.

---

## 17. CHECKLIST FOR TECH SETUP

- [ ] Python 3.9+ installed (`python --version`)
- [ ] Git installed (`git --version`)
- [ ] GitHub account created
- [ ] Virtual environment created (`python -m venv venv`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] IDE setup (VS Code recommended, install Python extension)
- [ ] First test run successful (`python analyze.py`)
- [ ] Dashboard loads without errors (`streamlit run dashboard/app.py`)
- [ ] Git repo initialized and pushed to GitHub

---

## 18. SIGN-OFF

**Tech Lead:** (To be assigned)  
**Reviewed By:** Ayush  
**Approved Date:** April 9, 2026

---

**Status: APPROVED FOR DEVELOPMENT**

*Next: Share with team. Begin Phase 0 setup on Day 1.*

---

## APPENDIX A: Installation Troubleshooting

### Problem: "pip: command not found"

**Solution:** Use `python -m pip` instead

```bash
python -m pip install -r requirements.txt
```

### Problem: "ModuleNotFoundError: No module named 'pandas'"

**Solution:** Install dependencies

```bash
pip install -r requirements.txt
```

### Problem: "error: externally-managed-environment"

**Solution:** Use virtual environment or `--break-system-packages`

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Problem: Streamlit doesn't load on localhost:8501

**Solution:** Check if port is in use, use different port

```bash
streamlit run dashboard/app.py --server.port 8502
```

---

## APPENDIX B: Quick Reference - Library Imports

```python
# Data
import pandas as pd
import numpy as np

# ML
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Stats
from scipy import stats

# Visualization
import plotly.express as px
import plotly.graph_objects as go

# Dashboard
import streamlit as st

# Dates
from datetime import datetime, timedelta
import python_dateutil as pdu
```

---

**Document Status: FINALIZED & READY FOR IMPLEMENTATION**
