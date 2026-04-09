# RIP.ARO - Product Requirements Document (PRD)

**Version:** 1.0  
**Date:** April 9, 2026  
**Status:** READY FOR IMPLEMENTATION  
**Team:** 3-4 people, Part-time, 9 days  
**Project Name:** RIP.ARO (formerly DriftGuard / FlowGuard / Riparo)

---

## 1. EXECUTIVE SUMMARY

### Problem Statement
Supply chain disruptions cost organizations billions annually. However, disruptions don't occur suddenly—they're preceded by operational drift: subtle, progressive degradations in supplier performance metrics. Traditional supply chain tools are reactive (alert after failure) or noisy (flag every anomaly). 

**RIP.ARO solves this:** We detect operational drift BEFORE it becomes a disruption, giving organizations 2-3 weeks of warning to take preventive action.

### Solution Overview
RIP.ARO is an **AI-driven supply chain disruption predictor** that:
- Detects TRENDING degradation in supplier metrics (not just anomalies)
- Assigns a single risk score (MDI: 0-100) combining multiple signals
- Recommends specific actions ranked by ROI
- Provides complete explainability (why is risk increasing?)

### Key Innovation
**Temporal Drift Velocity (TDV)** - measures not just HOW BAD metrics are, but HOW FAST they're GETTING WORSE. A supplier might have consistent anomalies, but if they're getting progressively worse, that's a leading indicator of imminent failure.

### Target Users
- **Supply Chain Directors** - Need early warning system for high-risk suppliers
- **Procurement Teams** - Need actionable recommendations (not just alerts)
- **Operations Managers** - Need to understand WHY risks are increasing
- **Financial Controllers** - Need ROI analysis for mitigation actions

### Success Metrics (Hackathon)
- ✅ Detects Supplier_B disruption by Day 52 (2-day lead time)
- ✅ Dashboard shows all 5 suppliers with risk rankings
- ✅ Actions tab recommends top 3 interventions with cost + ROI
- ✅ 3-minute demo that judges understand and remember
- ✅ Code is clean, commented, and deployable

---

## 2. PROBLEM & OPPORTUNITY

### Current State
1. **Reactive tools:** ERP dashboards show metrics, but no early warning
2. **Too many alerts:** Anomaly detection fires on every outlier, causing alert fatigue
3. **No explainability:** "Supplier X is at risk" without showing WHY
4. **No prescriptive action:** Tools identify problems but not solutions
5. **Cost of disruption:** Average supply chain disruption = $1-5M per incident

### Why RIP.ARO is Different

| Aspect | Traditional Tools | RIP.ARO |
|--------|------------------|-----------|
| **Detection** | Anomalies (point-in-time) | Drift (trend over time) |
| **Alert Type** | Reactive (after failure) | Proactive (2-3 weeks before) |
| **Explanation** | Metrics look bad | Here's why: +18% variance, TDV=72 |
| **Recommendation** | None | 3 actions ranked by ROI |
| **Data Required** | ERP + social media + APIs | Just historical metrics (CSV) |

### Market Opportunity
- **1000+ mid-market companies** with 50-200 suppliers (target addressable market)
- **Current tools:** SAP, Oracle, JDA (all reactive)
- **Gap:** Proactive, AI-driven early warning (does not exist in mid-market)
- **Price point:** $5-10K/year for supply chain of 200 suppliers

---

## 3. PRODUCT VISION & GOALS

### Vision Statement
*"RIP.ARO is the early warning system that prevents supply chain disruptions before they cascade."*

### Product Goals

1. **Detect drift before disruptions**
   - Alert users 2-3 weeks before supplier failure
   - Reduce disruption-related downtime by 50%

2. **Provide explainable AI**
   - Show exactly which metrics are degrading and at what rate
   - Build trust through transparency

3. **Enable action**
   - Recommend specific interventions (diversify, buffer, engage)
   - Show cost and ROI for each action

4. **Work with existing data**
   - No new data collection required
   - Integrate with ERP/CSV exports (not proprietary formats)

### Non-Goals (Out of Scope for Hackathon)
- ❌ Real-time API integrations (SAP, Salesforce, etc.)
- ❌ Multi-site inventory optimization
- ❌ Supplier relationship management (CRM)
- ❌ Blockchain/IoT tracking
- ❌ Advanced visualization (post-hackathon)

---

## 4. PRODUCT FEATURES & METRICS

### 4.1 Core Metrics

#### Micro-Disruption Index (MDI) - 0-100 Score
**Definition:** Combined risk score representing supplier disruption likelihood

**Calculation:**
```
MDI = (0.40 × Baseline Deviation) + (0.40 × TDV Score) + (0.20 × Anomaly Rate)
```

**Components:**
- **Baseline Deviation (40%):** How far current metrics deviate from first 30 days (z-scores)
- **TDV Score (40%):** Rate of metric degradation per week (0-100)
- **Anomaly Rate (20%):** Proportion of recent days (7-day window) with anomalies

**Classification:**
- 0-20: **STABLE** (Green) - Normal operations
- 20-35: **SLOW_DRIFT** (Yellow) - Monitor closely
- 35-50: **MODERATE_DRIFT** (Orange) - Prepare contingencies
- 50-70: **RAPID_DRIFT** (Orange-Red) - Take urgent action
- 70-100: **CRITICAL** (Red) - Emergency measures

**Example:**
```
Supplier_B at Day 70:
├─ Baseline Deviation: +2.1σ → 70 points (40% = 28)
├─ TDV Score: 72.0 → 72 points (40% = 28.8)
├─ Anomaly Rate: 35% → 35 points (20% = 7)
└─ MDI = 28 + 28.8 + 7 = 63.8 (RAPID_DRIFT) ⚠️
```

#### Temporal Drift Velocity (TDV) - 0-100 Score
**Definition:** Rate of metric degradation per week (captures TRENDING behavior)

**Why it matters:** 
- Supplier A: Consistently bad (high but stable variance)
- Supplier B: Getting progressively worse (high TDV)
→ Supplier B is more concerning (early warning signal)

**Calculation:**
1. For each metric, fit linear regression over last 21 days
2. Extract slope (degradation per day)
3. Normalize to 0-100 scale based on historical volatility
4. TDV = average across all metrics

**Example:**
```
Delivery Time Trend (last 21 days):
  Day 50: 7.2 days
  Day 71: 8.8 days
  → Slope = +0.076 days/day = +0.532 days/week
  → Normalized to 0-100 scale = 72 (TDV)
  
Interpretation: In 2 weeks, delivery time will increase by 1 day
```

#### Risk Propagation Index (RPI) - Optional (Post-MVP)
**Definition:** Cascade effects to downstream suppliers

**Concept:**
```
Supplier A fails
  ├─ Supplier B depends on A (30% of B's supply)
  │   → B's MDI increases by 25 points
  └─ Supplier C depends on B (50% of C's supply)
      → C's MDI increases by 15 points
```

**Not included in MVP** but framework for future enhancement.

### 4.2 Input Data Requirements

**Data Format:** CSV with columns
```
date, supplier, delivery_time_days, on_time_rate, partial_shipments, latency_ms
```

**Example:**
```
2026-01-01, Supplier_A, 7.2, 0.95, 0.02, 145
2026-01-01, Supplier_B, 7.1, 0.96, 0.01, 152
...
2026-03-31, Supplier_A, 7.3, 0.94, 0.03, 148
```

**Data Requirements:**
- Minimum: 30 days of historical data (baseline period)
- Recommended: 90 days
- Update frequency: Daily or weekly
- Suppliers: 3-500 (scales horizontally)

**Metrics Tracked:**
1. **Delivery Time (days)** - Days from order to receipt
2. **On-Time Rate (%)** - % of orders delivered by promise date
3. **Partial Shipments (%)** - % of orders received in full
4. **Network Latency (ms)** - Response time for order/shipment queries

---

## 5. FEATURES & USER FLOWS

### 5.1 Feature 1: Risk Overview Dashboard
**Purpose:** Quick snapshot of all suppliers ranked by risk

**User Story:**
> As a Supply Chain Director, I want to see all my suppliers ranked by MDI score so I can identify the highest-risk ones at a glance.

**Requirements:**
- [ ] Display bar chart: Suppliers ranked by MDI score (descending)
- [ ] Color-code by status: STABLE (green) → CRITICAL (red)
- [ ] Show latest 3 metrics: MDI, TDV, Deviation
- [ ] Sortable by: MDI, TDV, supplier name, status
- [ ] Export to CSV

**Success Criteria:**
- Load time < 2 seconds
- All 5+ suppliers visible without scrolling
- Color coding immediately obvious to judges

### 5.2 Feature 2: Deep Dive Analysis
**Purpose:** Detailed investigation of individual supplier

**User Story:**
> As an Operations Manager, I want to see why Supplier_B's risk is increasing so I can decide if we should engage or diversify.

**Requirements:**
- [ ] Select supplier from dropdown
- [ ] Show MDI trend chart (time series, last 90 days)
- [ ] Show key metrics individually: delivery time, on-time rate, partial shipments, latency
- [ ] Show deviation scores with baseline reference lines
- [ ] Display TDV breakdown by metric
- [ ] Add annotations when disruption detected

**Success Criteria:**
- Temporal drift pattern clearly visible for Supplier_B
- Judges can see degradation starting at Day 50
- Causality clear: "Delivery time increased 5%/week" leads to TDV increase

### 5.3 Feature 3: Action Recommendations
**Purpose:** Prescriptive guidance ranked by ROI

**User Story:**
> As a Procurement Manager, I want to see ranked recommendations for Supplier_B with costs and benefits so I can prioritize interventions.

**Requirements:**
- [ ] For each high-risk supplier, generate 2-5 action recommendations
- [ ] Each action shows:
  - Action name (e.g., "Shift 50% orders to alternative supplier")
  - Description (what does this do?)
  - Cost estimate ($K)
  - Risk reduction % (expected MDI decrease)
  - Days to implement
  - ROI calculation: (risk_reduction_value - cost) / cost
- [ ] Sort recommendations by ROI (descending)
- [ ] Filter by supplier or status
- [ ] Show all 3 actions for RAPID_DRIFT+ suppliers

**Success Criteria:**
- Top action for Supplier_B shows 14x ROI (realistic)
- Cost ranges from $0.5K (monitor) to $20K (emergency)
- Judges see clear trade-offs between cost and benefit

### 5.4 Feature 4: Metrics Reference
**Purpose:** Educate users on MDI, TDV, and other metrics

**User Story:**
> As a new user, I want to understand what MDI and TDV mean so I can trust the recommendations.

**Requirements:**
- [ ] Reference page explaining all metrics
- [ ] Plain-English definitions (not math)
- [ ] Visual examples (example: "MDI=67 means?")
- [ ] FAQ section for common questions
- [ ] Links to advanced documentation (optional post-hackathon)

**Success Criteria:**
- A 5-year-old could understand "higher number = worse"
- Judges read the reference and say "Oh, I get it now"

---

## 6. TECHNICAL ARCHITECTURE

### 6.1 High-Level Data Flow

```
Input Data (CSV)
    ↓
┌─────────────────────────────────────┐
│ FEATURE EXTRACTION LAYER            │
│ • Rolling means (7d, 14d)           │
│ • Volatility (std)                  │
│ • Trends (linear regression slope)  │
│ • Change rates (% change)           │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ BASELINE ENGINE                     │
│ • First 30 days = "healthy"         │
│ • Compute baseline stats (mean/std) │
│ • Deviation scores (z-scores)       │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ ANOMALY DETECTION                   │
│ • Isolation Forest per supplier     │
│ • Flag point anomalies              │
│ • Anomaly scores (0-1)              │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ TEMPORAL DRIFT VELOCITY             │ ⭐ CORE
│ • Linear regression (21d window)    │
│ • Slope = degradation per week      │
│ • Normalize to 0-100 scale          │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ MDI ENGINE                          │
│ • Combine: 40% deviation + 40% TDV  │
│  + 20% anomaly                      │
│ • Classify: STABLE...CRITICAL       │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ ACTION RECOMMENDER                  │
│ • Rule-based action mapping         │
│ • Cost + risk reduction estimates   │
│ • ROI calculation                   │
└─────────────────────────────────────┘
    ↓
┌─────────────────────────────────────┐
│ DASHBOARD (Streamlit)               │
│ • 4 tabs: Overview, Deep Dive,      │
│   Actions, Metrics                  │
│ • Interactive filters               │
│ • Export to CSV                     │
└─────────────────────────────────────┘
```

### 6.2 Module Responsibilities

| Module | Input | Output | Owner (Day 3+) |
|--------|-------|--------|---|
| **feature_extractor.py** | Raw CSV | Features (28 columns) | Person A |
| **baseline_engine.py** | Raw CSV | Deviation scores | Person A |
| **anomaly_detector.py** | Features | Anomaly flags + scores | Person B |
| **temporal_drift.py** | Raw CSV | TDV scores (0-100) | Person A |
| **mdi_engine.py** | All above | MDI + status | Person C |
| **action_recommender.py** | MDI scores | Actions + ROI | Person C |
| **dashboard/app.py** | All above | Interactive UI | Person B |
| **analyze.py** | CSV path | Full pipeline output | Integration (all) |

---

## 7. SUCCESS CRITERIA & ACCEPTANCE TESTS

### 7.1 Functional Requirements

| # | Requirement | Acceptance Test | Priority |
|---|-------------|-----------------|----------|
| F1 | Synthetic data generator | `python data/synthetic_generator.py` creates 450 rows with disruption at Day 50 | P0 |
| F2 | Feature extraction | 28 features computed, no NaN values | P0 |
| F3 | Baseline computation | Baseline = first 30 days, deviation scores normalize to z-scores | P0 |
| F4 | Anomaly detection | Isolation Forest trains per supplier, flags ~10% as anomalous | P0 |
| F5 | TDV calculation | TDV increases for Supplier_B starting Day 50 | P0 |
| F6 | MDI scoring | MDI = 40% dev + 40% TDV + 20% anomaly, ranges 0-100 | P0 |
| F7 | Risk classification | MDI < 20 = STABLE, 20-35 = SLOW, 35-50 = MOD, 50-70 = RAPID, 70+ = CRIT | P0 |
| F8 | Action recommendation | 2-5 actions per high-risk supplier, sorted by ROI | P0 |
| F9 | Dashboard tabs | 4 tabs: Overview, Deep Dive, Actions, Metrics (all functional) | P1 |
| F10 | Interactive filtering | Filter by supplier, status, metric (dashboard) | P1 |

### 7.2 Performance Requirements

| Metric | Target | Acceptance |
|--------|--------|-----------|
| Data load (450 rows) | < 1s | `time python analyze.py` < 5s total |
| Dashboard startup | < 3s | `streamlit run app.py` responsive |
| Feature extraction | < 2s | Computed for 5 suppliers instantly |
| MDI calculation | < 1s | All 450 rows computed instantly |
| Chart rendering | < 2s | Plotly charts load without lag |

### 7.3 Quality Requirements

| Aspect | Target | Acceptance |
|--------|--------|--------|
| Code coverage | 80%+ | Imports work, no runtime errors |
| Documentation | Full | Every function has docstring + example |
| Reproducibility | 100% | Same input = same output (seed=42) |
| Explainability | Clear | Judges can trace MDI = 67 → "why?" |

### 7.4 Hackathon-Specific Success

- ✅ **Day 2 checkpoint:** `python analyze.py` runs without errors
- ✅ **Day 5 checkpoint:** Dashboard shows all 5 suppliers + deep dive works
- ✅ **Day 8 checkpoint:** Actions tab shows recommendations + 3-min demo works
- ✅ **Day 9 checkpoint:** GitHub repo public, README complete, demo rehearsed

---

## 8. USER PERSONAS

### Persona 1: Sarah (Supply Chain Director)
- **Goals:** Reduce supply chain disruptions by 30%, improve visibility
- **Pain Points:** Gets alerts too late, can't prevent problems
- **Uses RIP.ARO:** Daily (morning review of risk dashboard)
- **Key Feature:** Overview tab (1-minute scan)

### Persona 2: Raj (Procurement Manager)
- **Goals:** Negotiate better terms with suppliers, identify alternatives
- **Pain Points:** Doesn't know when to diversify or renegotiate
- **Uses RIP.ARO:** 2-3x per week (deep dive on risky suppliers)
- **Key Feature:** Deep Dive + Actions tabs

### Persona 3: Lisa (Operations Manager)
- **Goals:** Maintain service levels, avoid disruption cascades
- **Pain Points:** "We saw it coming but didn't know what to do"
- **Uses RIP.ARO:** Ad-hoc (when notified of high-risk supplier)
- **Key Feature:** Actions tab (specific recommendations)

### Persona 4: Judge (Hackathon)
- **Goals:** See novel idea clearly demonstrated in 3 minutes
- **Pain Points:** Sees 50 projects, needs quick understanding
- **Uses RIP.ARO:** Live demo (4-minute walkthrough)
- **Key Feature:** Dashboard with clear Supplier_B disruption story

---

## 9. ROADMAP & PHASES

### Phase 0: Setup & Foundations (Days 1-2, 3 hrs)
**Goal:** Everyone comfortable with codebase

**Deliverables:**
- [ ] GitHub repo + folder structure
- [ ] Synthetic data generator working
- [ ] Feature extraction pipeline complete
- [ ] All modules importable

**Owner:** Team (all)

### Phase 1: Core Metrics (Days 3-4, 4 hrs)
**Goal:** Implement TDV + MDI (differentiating metrics)

**Deliverables:**
- [ ] Temporal Drift Velocity calculation
- [ ] Baseline engine + deviation scoring
- [ ] MDI engine + classification
- [ ] Action recommender
- [ ] `analyze.py` main script

**Owner:** Persons A, B, C

### Phase 2: Dashboard (Days 5-6, 4 hrs)
**Goal:** Build Streamlit app judges can interact with

**Deliverables:**
- [ ] Overview tab (bar chart of suppliers)
- [ ] Deep Dive tab (time series + metrics)
- [ ] Actions tab (recommendations)
- [ ] Metrics tab (reference)
- [ ] All interactivity tested

**Owner:** Persons A, B, C

### Phase 3: Polish & Presentation (Days 7-9, 3 hrs)
**Goal:** Perfect for demo

**Deliverables:**
- [ ] README.md + QUICKSTART.md complete
- [ ] Code comments + docstrings
- [ ] 3-minute demo script rehearsed
- [ ] GitHub Actions / CI optional
- [ ] Final commit + GitHub link

**Owner:** Team (all)

---

## 10. COMPETITIVE ANALYSIS

### Competitors

| Tool | Strength | Weakness |
|------|----------|----------|
| **SAP Integrated Business Planning** | Enterprise-grade | Reactive, requires expensive implementation |
| **JDA Demand Sensing** | Real-time integrations | Overkill for small suppliers, black-box |
| **Tableau / Looker** | Great viz | No ML, requires manual dashboards |
| **Custom ERP dashboards** | Free | No intelligence, alert fatigue |

### RIP.ARO Advantage

1. **Proactive** - Detects drift 2-3 weeks before failure (vs. reactive alerts)
2. **Lightweight** - Works with CSV exports, no APIs (vs. SAP's implementation nightmare)
3. **Actionable** - Recommends specific interventions (vs. dashboards that show metrics)
4. **Explainable** - Clear why risk is increasing (vs. black-box ML)
5. **Affordable** - $5-10K/year (vs. SAP's $100K+)

---

## 11. RISKS & MITIGATION

| Risk | Impact | Likelihood | Mitigation |
|------|--------|-----------|-----------|
| **Disruption pattern not visible in demo** | Judges miss core value | LOW | Disruption injected at Day 50, guaranteed visible |
| **Dashboard too slow** | Poor user experience | MEDIUM | Streamlit optimized, datasets small (450 rows) |
| **TDV calculation too complex for judges** | They don't understand innovation | MEDIUM | Have 30-second explanation in slides |
| **Team member goes offline** | Work stalls | MEDIUM | Modular code; others can take over |
| **Metrics don't align with reality** | Algorithm seems arbitrary | MEDIUM | Use synthetic data WITH KNOWN disruption pattern |
| **Code has bugs on demo day** | Crash live in front of judges | LOW | Test daily, have backup data/demo |

---

## 12. DEFINITION OF DONE

A feature is **DONE** when:

- ✅ Code written + tested (no crashes)
- ✅ Docstrings + inline comments complete
- ✅ Handles edge cases (empty data, NaNs, etc.)
- ✅ Performance acceptable (< 5s for full pipeline)
- ✅ Checked into GitHub with clear commit message
- ✅ Works in isolation AND integrated with other modules

---

## 13. APPENDIX: TERMINOLOGY

| Term | Definition |
|------|-----------|
| **Baseline** | First 30 days of data (assumed healthy supplier behavior) |
| **Deviation** | How far current metrics deviate from baseline (z-scores) |
| **Drift** | Progressive degradation in metrics over time (TRENDING) |
| **TDV** | Temporal Drift Velocity = rate of metric degradation per week |
| **MDI** | Micro-Disruption Index = combined risk score (0-100) |
| **Disruption** | Supplier failure (missed orders, quality issues, bankruptcy) |
| **Anomaly** | One-off unusual event (not necessarily predictive of failure) |
| **ROI** | Return on Investment = (benefit - cost) / cost |
| **Lead Time** | Days between risk detection and actual failure |

---

## 14. SIGN-OFF

**Product Owner:** Ayush (Lead)  
**Tech Lead:** (To be assigned)  
**Design Lead:** (To be assigned)  
**Stakeholders:** ComputeX Hackathon Judges

**Approval Date:** April 9, 2026  
**Last Updated:** April 9, 2026

---

**Document Status: APPROVED FOR DEVELOPMENT**

*Next: Review TECHSTACK.md for implementation details*
