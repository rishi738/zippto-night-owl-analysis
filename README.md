
# Zippto Night Owl — Business & Profitability Analytics

India AI Open | Round 2 | Data Analyst (Build)

**Author:** Sidda Raghava Venki Rishith  
**Institution:** IIITDM Jabalpur  
**Tools:** Python, Pandas, NumPy, DuckDB, SQL, SciPy, Statsmodels, Plotly, Streamlit

---

## 1. Project Overview

Zippto, a 10-minute grocery delivery platform, introduced
nighttime delivery between 12 AM and 4 AM across four cities.

The initiative created a strategic disagreement:

- **CFO:** Nighttime operations are financially unsustainable.
- **Growth Team:** Nighttime delivery builds customer habits
  and creates long-term growth opportunities.

This project evaluates operational performance, unit economics,
customer behavior and experimental outcomes to recommend
a financially sustainable business strategy.

## Submission Deliverables

| Deliverable | Link |
|---|---|
| Final Project Report | [View Report](Zippto_Night_Owl_Final_Report.pdf) |
| Live Interactive Dashboard | [Launch Dashboard](https://zippto-night-owl-rishi.streamlit.app/) |
| CFO Decision Memo | [View Memo](Zippto_CFO_Decision_Memo.pdf) |
| AI Judgment and Validation | [View Documentation](AI_JUDGMENT.md) |
| Data Cleaning | [Notebook 01](01_data_cleaning.ipynb) |
| Unit Economics | [Notebook 02](02_unit_economics.ipynb) |
| 12 Business Questions & SQL | [Notebook 03](03_business_questions.ipynb) |
| Experiment Analysis | [Notebook 04](04_experiment_analysis.ipynb) |
| Bonus Analysis & Forecasting | [Notebook 05](05_bonus_analysis.ipynb) |


### Study Scope

| Parameter | Details |
|---|---|
| Analysis period | 3 August – 22 November 2026 |
| Night Owl launch | 28 September 2026 |
| Historical observation | 16 weeks |
| Post-launch observation | 8 weeks |
| Cities | Bengaluru, Mumbai, Hyderabad, Gurugram |
| Registered customers | 42,000 |
| Stores | 28 |
| Night-enabled stores | 16 |
| Riders | 240 |
| Raw transaction rows | 340,249 |
| Cleaned delivered orders | 316,981 |

---

## 2. Executive Summary

The Night Owl initiative generated substantial demand but
remained unprofitable after accounting for nighttime
operating costs.

| Key Performance Indicator | Result |
|---|---:|
| Post-launch delivered orders | 173,726 |
| Nighttime delivered orders | 29,343 |
| Nighttime order share | 16.89% |
| Nighttime gross GMV | INR 1.39 crore |
| Nighttime average order value | INR 475.08 |
| Nighttime repeat customer rate | 85.72% |
| Nighttime on-time delivery rate | 80.31% |
| Nighttime contribution margin/order | -INR 21.52 |
| Total nighttime contribution margin | -INR 6.32 lakh |
| Required demand growth to break even | 44.18% |

### Business Recommendation

Selectively continue Night Owl rather than expanding
operations across all four cities.

- Prioritize Bengaluru for controlled continuation.
- Optimize Mumbai before further expansion.
- Consider reducing or suspending operations in Hyderabad
  and Gurugram.
- Replace blanket free delivery with targeted incentives.
- Evaluate decisions using incremental contribution margin
  rather than order volume alone.

---

## 3. Interactive Dashboard

**Live dashboard:** [Open Zippto Night Owl Dashboard](https://zippto-night-owl-rishi.streamlit.app/)

The Streamlit dashboard provides:

- Executive KPI monitoring
- City, hour-band, week and experiment-group filters
- Weekly and hourly demand analysis
- Day versus night performance comparison
- City and store-level profitability
- Contribution margin breakdown
- Break-even and scenario analysis
- A/B experiment performance
- Statistical significance and novelty analysis
- Data quality monitoring
- Natural-language business questions
- Downloadable analytical evidence

---

## 4. Repository Structure

```text
zippto-night-owl-analysis/
|
|-- 01_data_cleaning.ipynb
|-- 02_unit_economics.ipynb
|-- 03_business_questions.ipynb
|-- 04_experiment_analysis.ipynb
|-- 05_bonus_analysis.ipynb
|
|-- app.py
|-- ask_data.py
|-- test_ask_data.py
|
|-- processed/
|   |-- business_questions/
|   |-- experiment/
|   |-- bonus/
|   |-- data_quality_audit.csv
|   |-- row_reconciliation.csv
|   |-- city_night_economics.csv
|   |-- city_hour_summary.csv
|   |-- store_night_economics.csv
|   |-- break_even_analysis.csv
|   |-- scenario_analysis.csv
|   |-- refund_sensitivity.csv
|   |-- weekly_summary.csv
|   |-- unit_economics_summary.csv
|   |-- other analytical outputs
|
|-- cost_sheet.json
|-- cost_rider_by_hour.csv
|-- questions.md
|-- DATASET_README.md
|-- requirements.txt
|-- requirements-analysis.txt
|-- .gitignore
|-- README.md
```

Raw transaction files, customer-level analytical datasets,
large processed files and authentication credentials are
excluded from the public repository.

---

## 5. M1 — Data Cleaning and Validation

Notebook: `01_data_cleaning.ipynb`

The data preparation pipeline addresses:

- Exact and normalized duplicate records
- Inconsistent city names
- Mixed UTC and IST timestamps
- Test transactions
- Cancelled orders
- Negative refund transactions
- Missing promotional codes
- Missing delivery durations
- Referential integrity
- Invalid numerical values

### Data Quality Audit

| Issue | Records identified |
|---|---:|
| Raw transaction rows | 340,249 |
| Exact duplicate rows | 1,133 |
| Additional normalized duplicates | 2,569 |
| Total duplicates removed | 3,702 |
| Non-standard city values | 102,359 |
| UTC timestamps converted | 102,224 |
| Test orders removed after deduplication | 900 |
| Refund transactions reconciled | 10,005 |
| Cancelled transactions excluded | 8,661 |
| Final delivered orders | 316,981 |

Issue counts may overlap and are measured at different
stages of the cleaning pipeline.

### Row Reconciliation

| Processing stage | Remaining rows |
|---|---:|
| Raw transactions | 340,249 |
| After duplicate removal | 336,547 |
| After test order removal | 335,647 |
| Final delivered orders | 316,981 |

Refund transactions were matched to their original delivered
orders instead of being treated as independent deliveries.

All analytical timestamps were standardized to IST before
hour-band classification.

---

## 6. M2 — Unit Economics

Notebook: `02_unit_economics.ipynb`

### Financial Definitions

```text
Net GMV = Gross GMV - Refund Amount

Net Revenue =
    0.22 × (Gross GMV - Discount) + Delivery Fee

Variable Cost =
    Rider Cost + Packaging Cost

Contribution Margin Before Fixed Costs =
    Net Revenue - Variable Cost

Contribution Margin =
    Contribution Margin Before Fixed Costs
    - Nighttime Fixed Operating Costs
```

### Cost Assumptions

| Cost component | Amount |
|---|---:|
| Gross margin on goods | 22% |
| Packaging per order | INR 7 |
| Nighttime rider cost per order | INR 58 |
| Nighttime fixed cost per enabled store-night | INR 2,300 |
| Total enabled store-nights | 896 |
| Total nighttime fixed costs | INR 20,60,800 |

A complete store-night calendar was constructed to ensure
fixed costs are included even when an enabled store receives
zero orders. No zero-order store-nights were observed.

### Post-Launch Day vs Night Performance

| Metric | Day | Night |
|---|---:|---:|
| Delivered orders | 144,383 | 29,343 |
| Average order value | INR 575.30 | INR 475.08 |
| Average rider cost | INR 34.81 | INR 58.00 |
| CM before fixed/order | INR 97.17 | INR 48.71 |
| CM after fixed/order | INR 97.17 | -INR 21.52 |
| On-time delivery | 66.58% | 80.31% |
| Refund rate | 1.81% | 2.72% |

### City-Level Nighttime Profitability

| City | Night orders | CM/order | Total CM |
|---|---:|---:|---:|
| Bengaluru | 10,070 | -INR 1.77 | -INR 17,815.72 |
| Mumbai | 8,973 | -INR 9.41 | -INR 84,421.58 |
| Gurugram | 5,239 | -INR 50.65 | -INR 2,65,379.95 |
| Hyderabad | 5,061 | -INR 52.14 | -INR 2,63,896.17 |

Bengaluru is closest to profitability, while Hyderabad has
the weakest contribution margin per order.

Hyderabad and Gurugram together account for approximately
83.81% of nighttime contribution losses.

### Break-Even Analysis

| Metric | Result |
|---|---:|
| Current nighttime orders | 29,343 |
| Break-even orders | 42,308 |
| Additional orders required | 12,965 |
| Required demand growth | 44.18% |
| Current orders/store-night | 32.75 |
| Break-even orders/store-night | 47.22 |

The analysis also evaluates demand growth, fixed-cost
reduction, rider-cost optimization and combined scenarios.

Refund-adjusted profitability is included as a sensitivity
analysis rather than silently modifying the supplied
revenue definition.

---

## 7. M3 — Business Questions

Notebook: `03_business_questions.ipynb`

All 12 required business questions are answered using
DuckDB SQL queries and validated analytical datasets.

| Question | Key result |
|---|---|
| Q1. Cleaned delivered orders | 316,981 |
| Q2. Highest post-launch net GMV city | Bengaluru |
| Q3. Nighttime order share | 16.89% |
| Q4. Nighttime average order value | INR 475.08 |
| Q5. Nighttime on-time delivery | 80.31% |
| Q6. Nighttime contribution margin/order | -INR 21.52 |
| Q7. Worst city by night margin/order | Hyderabad |
| Q8. Nighttime repeat customer rate | 85.72% |
| Q9. Nighttime refund rate | 2.72% |
| Q10. Duplicates removed | 3,702 |
| Q11. Raw UTC timestamp rows | 102,224 |
| Q12. Free delivery demand lift | 14.85% |

Individual query outputs are available in
`processed/business_questions/`.

---

## 8. M4 — Free Delivery Experiment

Notebook: `04_experiment_analysis.ipynb`

The randomized experiment compares customers assigned
free nighttime delivery against customers assigned
standard delivery fees.

The analysis follows an intention-to-treat approach,
including assigned customers who placed zero orders.

### Experiment Results

| Metric | Control | Free delivery |
|---|---:|---:|
| Assigned customers | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.6501 | 0.7467 |
| Conversion rate | 21.18% | 21.53% |
| Average order value | INR 474.54 | INR 475.54 |
| CM before fixed/user | INR 40.30 | INR 27.82 |

### Statistical Findings

- Night orders per assigned user increased by 14.85%.
- Demand lift was statistically significant.
- Contribution margin before fixed costs per assigned user
  declined by 30.96%, also statistically significant.
- Conversion and average order value differences were
  not statistically significant.
- Sample ratio mismatch and baseline balance were evaluated.
- Customer-level statistical tests and 95% confidence
  intervals are included in the notebook.

### Novelty Effect

| Period | Treatment demand lift |
|---|---:|
| Week 1 | 36.57% |
| First four weeks | 22.37% |
| Last four weeks | 7.46% |
| Week 8 | -0.03% |

The treatment effect declined substantially over time,
consistent with a novelty effect wearing off.

This does not independently establish long-term
customer habit formation.

### Experiment Recommendation

Do not continue blanket free delivery without modification.
Test targeted incentives, minimum basket requirements
and city-specific delivery pricing.

---

## 9. M5 — Interactive Business Dashboard

The Streamlit dashboard translates the analytical findings
into an interactive decision-support interface.

The dashboard includes executive KPIs, financial analysis,
operational performance, store-level drill-down,
experimental outcomes and supporting evidence.

Application entry point: `app.py`

---

## 10. Bonus 1 — Daytime Spillover Analysis

Notebook: `05_bonus_analysis.ipynb`

This analysis evaluates whether nighttime adoption is
associated with changes in daytime customer behavior.

| Customer segment | Daytime order growth |
|---|---:|
| Night adopters | -0.43% |
| Non-adopters | +1.12% |

The difference in customer-level order changes was not
statistically significant.

Randomized treatment comparisons were also performed to
evaluate potential daytime financial benefits.

Estimated daytime contribution gains partially offset
nighttime experimental losses, but combined incremental
contribution margin point estimates remained negative.

The analysis distinguishes observational associations
from randomized treatment effects.

---

## 11. Bonus 2 — Four-Week Demand Forecast

Notebook: `05_bonus_analysis.ipynb`

Three forecasting approaches were evaluated:

1. Naive forecasting
2. Three-week moving average
3. Linear trend forecasting

Expanding-window backtesting selected the naive model
based on its lowest mean absolute error.

### Model Evaluation

| Model | MAE |
|---|---:|
| Naive | 55.00 |
| Moving average | 57.25 |
| Linear trend | 118.14 |

### Forecast Results

| Metric | Projection |
|---|---:|
| Forecast period | 23 Nov – 20 Dec 2026 |
| Weekly night orders | 3,538 |
| Four-week night orders | 14,152 |
| Projected gross GMV | INR 67.23 lakh |
| Projected contribution margin | -INR 3.41 lakh |
| Projected contribution margin/order | -INR 24.10 |

The forecast includes approximate uncertainty intervals,
profitability scenarios and operational break-even targets.

The forecast is based on the historical dataset cutoff,
not current live operational information.

---

## 12. Bonus 3 — Ask the Data

Files:

- `ask_data.py`
- `test_ask_data.py`

The dashboard includes a deterministic, rule-based
natural-language analytics engine.

### Features

- 14 supported analytical intents
- 27 analytical datasets
- Automatic intent classification
- City and hour-band detection
- Ranking detection
- Data-grounded numerical answers
- Supporting evidence tables
- Transparent calculation methodology
- Business interpretations
- Unsupported-query handling

### Architecture

```text
Natural-Language Question
          |
          v
Question Normalization
          |
          v
Intent and Entity Detection
          |
          v
Automatic Answer Routing
          |
          v
Validated Analytical Dataset
          |
          v
Answer + Evidence + Methodology
```

### Example Questions

- Which city has the worst night profitability?
- How many night orders are needed to break even?
- Did free delivery increase demand?
- What is the night repeat customer rate?
- Did the novelty effect decline?
- What is the projected four-week loss?
- Should Zippto continue Night Owl?

### Validation

| Validation category | Checks passed |
|---|---:|
| Dataset loading | 27 |
| Question interpretation | 14 |
| Direct answer generation | 35 |
| Supported end-to-end questions | 26 |
| Unsupported questions | 11 |
| Total | 113 |

The engine does not require an external LLM API.

It supports predefined analytical intents rather than
unrestricted natural-language conversation. Answers use
historical analytical datasets and are independent of
dashboard sidebar filters.

---

## 13. Installation and Reproduction

### Clone the Repository

```bash
git clone https://github.com/rishi738/zippto-night-owl-analysis.git

cd zippto-night-owl-analysis
```

### Install Dependencies

For the analytical notebooks:

```bash
pip install -r requirements-analysis.txt
```

For the dashboard:

```bash
pip install -r requirements.txt
```

### Dataset Setup

Obtain the original competition dataset through the
authorized competition distribution channel.

Place the required CSV and JSON files in the project root.

Refer to `DATASET_README.md` for the original dataset
description.

### Execute the Analysis

Run the notebooks in the following order:

1. `01_data_cleaning.ipynb`
2. `02_unit_economics.ipynb`
3. `03_business_questions.ipynb`
4. `04_experiment_analysis.ipynb`
5. `05_bonus_analysis.ipynb`

Execute all notebook cells sequentially to regenerate
the analytical outputs.

### Run the Question Engine Tests

```bash
python test_ask_data.py
```

### Launch the Dashboard

```bash
python -m streamlit run app.py
```

The dashboard requires its processed order-level input
file or authorized access to the configured private
data source. Authentication credentials are not included
in the repository.

---

## 14. Assumptions and Limitations

- Nighttime is defined as 00:00 inclusive to 04:00
  exclusive in IST.
- The post-launch analysis covers eight weeks.
- Revenue and cost calculations follow the supplied
  competition cost definitions.
- Refund-adjusted profitability is evaluated separately
  as a sensitivity analysis.
- Break-even scenarios assume stable unit economics
  and operating conditions.
- Experiment conclusions apply to the observed
  randomized intervention and study period.
- Observational customer segmentation does not
  establish causality.
- Forecasting is constrained by eight historical
  nighttime demand observations.
- Forecast uncertainty intervals are approximate.
- The question engine supports predefined analytical
  intents and limited filtering.
- Long-term customer lifetime value is not available.

---

## 15. Data Handling and Security

The project uses the Zippto Night Owl dataset supplied
for India AI Open, Round 2.

Raw transaction files, customer-level analytical datasets
and authentication credentials are excluded from the
public GitHub repository.

The deployed dashboard uses a restricted data source
for its order-level analytical input.

The original dataset documentation is preserved in
`DATASET_README.md`.

Dataset access, hosting and redistribution remain subject
to the competition organizer's applicable permissions.

---

## 16. Conclusion

Night Owl demonstrates strong customer engagement but
currently suffers from unfavorable nighttime unit economics.

The findings support a selective, city-specific operating
strategy rather than unrestricted expansion.

The recommended approach prioritizes sustainable
contribution margin, targeted incentives, operational
efficiency and controlled experimentation.

---

## Author

**Sidda Raghava Venki Rishith**

B.Tech — Mechanical Engineering  
IIITDM Jabalpur

India AI Open — Data Analyst (Build)
