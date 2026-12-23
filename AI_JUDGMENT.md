# AI Usage, Validation and Analytical Judgment

## 1. Purpose of AI Assistance

AI was used as a supporting tool throughout the Zippto Night Owl analysis to accelerate development, explore analytical approaches, debug code and improve communication of business findings.

The analysis was executed locally using Python, Jupyter Notebook, DuckDB and Streamlit. AI-generated code and recommendations were evaluated through execution, numerical reconciliation, statistical checks and dashboard testing.

## 2. Where AI Assisted

| Analytical Stage | AI Assistance |
|---|---|
| Data Cleaning | Suggested timestamp normalization, duplicate detection, refund reconciliation and validation checks. |
| Unit Economics | Assisted with contribution margin calculations, fixed-cost allocation and break-even modelling. |
| Business Questions | Assisted in developing DuckDB SQL queries and interpreting query outputs. |
| Experiment Analysis | Suggested randomization checks, hypothesis tests, confidence intervals and novelty-effect analysis. |
| Dashboard | Assisted with Streamlit development, visualizations, interactive filters and deployment troubleshooting. |
| Forecasting | Suggested candidate forecasting models, backtesting methods and profitability scenarios. |
| Ask the Data | Assisted in developing a rule-based natural-language question interface with traceable evidence. |
| Business Communication | Assisted in structuring the CFO decision memo and communicating analytical findings. |

## 3. How AI Outputs Were Validated

AI-generated outputs were not treated as automatically correct. The following validation procedures were executed during the analysis.

### 3.1 Data Quality Validation

- Reconciled 340,249 raw records to 316,981 cleaned delivered orders.
- Verified the removal of 3,702 duplicate records and 900 test records after deduplication.
- Converted 102,224 UTC timestamps to IST before final duplicate detection.
- Confirmed that all 10,005 refund records matched their original delivered orders.
- Verified that gross GMV minus refunds equalled net GMV, with zero reconciliation difference.
- Checked dimension-table relationships, missing values and invalid numerical values.

### 3.2 Financial Validation

- Calculated net revenue using the formula specified in the provided cost sheet.
- Constructed a complete calendar of 896 eligible store-nights to ensure fixed costs were included even if a store-night had no orders.
- Reconciled total allocated nighttime fixed costs to ₹2,060,800.
- Tested an alternative refund-adjusted contribution margin calculation to assess sensitivity to accounting assumptions.
- Cross-checked key business metrics using DuckDB SQL queries.

### 3.3 Experiment Validation

- Checked the treatment-control allocation for sample ratio mismatch.
- Evaluated pre-experiment customer characteristics and activity.
- Retained all 42,000 assigned customers in the intention-to-treat analysis, including customers who placed no nighttime orders.
- Verified observed delivery-fee compliance.
- Calculated customer-level statistical tests and 95% confidence intervals.
- Distinguished statistically significant results from descriptive observations.

### 3.4 Forecast and Dashboard Validation

- Compared three forecasting methods using expanding-window backtesting.
- Selected the naive forecasting model based on observed validation performance.
- Tested dashboard filters against notebook-generated results.
- Verified public dashboard accessibility in an incognito browser.
- Tested supported questions, unsupported questions and downloadable evidence in the Ask the Data interface.

## 4. A Specific Instance Where AI Was Wrong

**Location:** `04_experiment_analysis.ipynb`

During the experiment analysis, AI-generated code referenced the variable `baseline_control` before it had been defined.

The following error occurred during notebook execution:

```text
NameError: name 'baseline_control' is not defined
```

**Detection:** The error was identified while executing the notebook locally.

**Correction:** The baseline customer dataset was explicitly divided into control and free-delivery subsets before executing the statistical comparisons.

**Verification:** The corrected code was rerun successfully, allowing the baseline balance analysis to proceed.

**Learning:** AI-generated code may contain missing dependencies or incorrect execution assumptions. Notebook execution, variable initialization and output validation are necessary before accepting analytical results.

## 5. Analytical Judgment and Business Interpretation

### 5.1 Demand Growth Does Not Necessarily Mean Profitability

Free delivery increased nighttime orders per assigned customer by 14.85%, but reduced contribution margin before fixed costs per assigned customer by 30.96%.

Therefore, demand growth alone was not considered sufficient evidence for expanding the free-delivery policy.

### 5.2 Delivery Performance Requires Context

Nighttime on-time delivery was 80.31%, compared with 66.58% during daytime.

However, nighttime orders had a longer promised delivery duration and a higher actual average delivery time. Consequently, the higher on-time percentage was not interpreted as evidence of faster delivery.

### 5.3 Repeat Usage Does Not Establish Causality

Although 85.72% of nighttime customers placed at least two nighttime orders, this does not establish that Night Owl created a lasting customer habit.

The declining experimental treatment effect and limited observation period were considered when interpreting customer retention.

### 5.4 City-Level Economics Matter

A uniform expansion or shutdown strategy would overlook substantial differences in city-level profitability.

Bengaluru was close to break-even, while Hyderabad and Gurugram accounted for approximately 83.81% of nighttime losses.

The recommended strategy was selective continuation, operational optimization and targeted experimentation rather than unrestricted expansion.

## 6. Limitations and Responsible AI Usage

- AI-generated code can contain logical errors, missing dependencies and unsupported assumptions.
- Statistical significance does not necessarily imply commercial significance.
- Observational customer-segment comparisons do not establish causal relationships.
- Forecasts are conditional estimates rather than guaranteed future outcomes.
- Shared fixed-cost allocations should be interpreted carefully when comparing experimental groups.
- The Ask the Data interface uses predefined analytical routing and verified aggregate datasets rather than unrestricted AI-generated calculations.
- Long-term customer lifetime value and retention cannot be established from the available eight-week post-launch observation period.

## 7. Conclusion

AI accelerated the analytical workflow, but execution, reconciliation, statistical validation and business interpretation remained essential to establishing reliable findings.

The final recommendation prioritizes sustainable contribution margin, city-specific operating decisions and evidence-based experimentation rather than short-term order growth alone.
:::