import pandas as pd
import re
from pathlib import Path
from functools import lru_cache


BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "processed"


DATA_SOURCES = {
    "city_night": "city_night_economics.csv",
    "city_hour": "city_hour_summary.csv",
    "unit_economics": "unit_economics_summary.csv",
    "break_even": "break_even_analysis.csv",
    "weekly": "weekly_summary.csv",

    "experiment": "experiment/experiment_summary.csv",
    "experiment_tests": "experiment/experiment_statistical_tests.csv",
    "novelty": "experiment/weekly_treatment_lift.csv",

    "daytime": "bonus/daytime_segment_summary.csv",
    "spillover": "bonus/daytime_itt_tests.csv",
    "financial_offset": "bonus/financial_offset_summary.csv",

    "forecast": "bonus/four_week_forecast.csv",
    "forecast_financials": "bonus/forecast_financials.csv",
    "forecast_scenarios": "bonus/forecast_scenarios.csv",
    "operational_targets": "bonus/forecast_operational_targets.csv",

    "q1": "business_questions/Q01_delivered_orders.csv",
    "q2": "business_questions/Q02_city_net_gmv.csv",
    "q3": "business_questions/Q03_night_order_share.csv",
    "q4": "business_questions/Q04_gmv_aov.csv",
    "q5": "business_questions/Q05_delivery_performance.csv",
    "q6": "business_questions/Q06_contribution_margin.csv",
    "q7": "business_questions/Q07_worst_city.csv",
    "q8": "business_questions/Q08_repeat_customers.csv",
    "q9": "business_questions/Q09_refund_rate.csv",
    "q10": "business_questions/Q10_duplicates_removed.csv",
    "q11": "business_questions/Q11_utc_timestamps.csv",
    "q12": "business_questions/Q12_experiment_performance.csv"
}
@lru_cache(maxsize=None)
def load_dataset(dataset_name):

    if dataset_name not in DATA_SOURCES:
        raise ValueError(
            f"Unknown dataset: {dataset_name}"
        )

    file_path = (
        PROCESSED_DIR / DATA_SOURCES[dataset_name]
    )

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required data file not found: {file_path}"
        )

    return pd.read_csv(file_path)

CITY_ALIASES = {
    "Bengaluru": ["bengaluru", "bangalore", "blr"],
    "Mumbai": ["mumbai", "bombay"],
    "Hyderabad": ["hyderabad", "hyd"],
    "Gurugram": ["gurugram", "gurgaon", "ggn"]
}


def normalize_question(question):

    question = question.lower().strip()

    question = re.sub(r"[^a-z0-9\s]", " ", question)

    question = re.sub(r"\s+", " ", question)

    return question.strip()


def contains_any(question, keywords):

    return any(
        re.search(
            r"\b" + re.escape(keyword) + r"\b",
            question
        )
        for keyword in keywords
    )


def detect_city(question):

    for city, aliases in CITY_ALIASES.items():

        if contains_any(question, aliases):
            return city

    return None


def detect_hour_band(question):

    night = contains_any(
        question,
        ["night", "nighttime", "midnight", "night owl"]
    )

    day = contains_any(
        question,
        ["day", "daytime"]
    )

    if night and day:
        return "Both"

    if night:
        return "Night"

    if day:
        return "Day"

    return None


def detect_ranking(question):

    if contains_any(
        question,
        ["worst", "lowest", "least", "minimum", "bottom"]
    ):
        return "lowest"

    if contains_any(
        question,
        ["best", "highest", "most", "maximum", "top"]
    ):
        return "highest"

    return None
INTENT_RULES = {
    "forecast": [
        "forecast", "prediction", "predict",
        "projected", "next four weeks",
        "next 4 weeks", "future demand"
    ],

    "break_even": [
        "break even", "breakeven",
        "required growth", "fixed cost reduction"
    ],

    "spillover": [
        "spillover", "cannibalization",
        "daytime adoption", "daytime behaviour",
        "daytime behavior", "daytime profitability",
        "daytime ordering"
    ],

    "novelty": [
        "novelty", "habit formation",
        "treatment decay", "effect decay"
    ],

    "experiment": [
        "experiment", "free delivery",
        "treatment", "control group",
        "a b test", "ab test",
        "statistical significance"
    ],

    "data_quality": [
        "duplicate", "duplicates", "utc",
        "data quality", "test orders",
        "data cleaning"
    ],

    "retention": [
        "repeat", "retention",
        "returning customers", "loyalty"
    ],

    "refund": [
        "refund", "refunds", "refund rate"
    ],

    "delivery": [
        "on time", "punctual", "punctuality",
        "sla", "delivery performance",
        "delivery time", "late deliveries"
    ],

    "profitability": [
        "profit", "profitability",
        "margin", "contribution margin",
        "loss", "losses", "profitable"
    ],

    "aov": [
        "aov", "average order value",
        "basket size", "basket value"
    ],

    "revenue": [
        "gmv", "revenue", "sales"
    ],

    "demand": [
        "orders", "order count", "demand",
        "volume", "order share"
    ],

    "strategy": [
        "recommendation", "strategy",
        "continue", "shut down",
        "decision", "recommend"
    ]
}


def detect_intent(question):

    for intent, keywords in INTENT_RULES.items():

        if contains_any(question, keywords):
            return intent

    return "unknown"


def interpret_question(question):

    normalized = normalize_question(question)

    return {
        "original_question": question,
        "normalized_question": normalized,
        "intent": detect_intent(normalized),
        "city": detect_city(normalized),
        "hour_band": detect_hour_band(normalized),
        "ranking": detect_ranking(normalized)
    }
def create_answer(
    answer,
    source=None,
    calculation=None,
    table=None,
    interpretation=None,
    status="success"
):

    return {
        "status": status,
        "answer": answer,
        "source": source,
        "calculation": calculation,
        "table": table,
        "interpretation": interpretation
    }


def format_currency(value, decimals=2):

    return f"₹{value:,.{decimals}f}"


def format_number(value, decimals=0):

    return f"{value:,.{decimals}f}"


def format_percentage(value, decimals=2):

    return f"{value:.{decimals}f}%"

def answer_demand(parsed):

    city = parsed["city"]
    band = parsed["hour_band"]
    ranking = parsed["ranking"]
    question = parsed["normalized_question"]

    if contains_any(question, ["share", "percentage", "proportion"]):

        if city or band == "Day":
            return create_answer(
                "This share query is not currently supported.",
                status="unsupported"
            )

        df = load_dataset("q3")
        row = df.iloc[0]

        return create_answer(
            answer=(
                f"Night orders account for "
                f"{format_percentage(row['night_order_share_pct'])} "
                f"of post-launch delivered orders."
            ),
            source=DATA_SOURCES["q3"],
            calculation="Night orders / post-launch orders × 100",
            table=df
        )

    if (
        city or band or ranking
        or contains_any(question, ["post launch"])
    ):

        df = load_dataset("city_hour").copy()

        if city:
            df = df[df["city"] == city]

        if band in ["Day", "Night"]:
            df = df[df["hour_band"] == band]

        if ranking:

            summary = (
                df.groupby("city", as_index=False)
                ["total_orders"].sum()
                .sort_values(
                    "total_orders",
                    ascending=(ranking == "lowest")
                )
            )

            row = summary.iloc[0]

            return create_answer(
                answer=(
                    f"{row['city']} has the "
                    f"{ranking} post-launch order volume "
                    f"with {format_number(row['total_orders'])} orders."
                ),
                source=DATA_SOURCES["city_hour"],
                calculation="Sum of delivered orders by city",
                table=summary
            )

        total = df["total_orders"].sum()

        return create_answer(
            answer=(
                f"{format_number(total)} delivered orders "
                f"during the post-launch period "
                f"({city or 'All cities'}, "
                f"{band or 'All hours'})."
            ),
            source=DATA_SOURCES["city_hour"],
            calculation="Sum of delivered orders for selected scope",
            table=df
        )

    df = load_dataset("q1")

    total = df["total_delivered_orders"].iloc[0]

    return create_answer(
        answer=(
            f"{format_number(total)} cleaned delivered "
            f"orders across all 16 weeks."
        ),
        source=DATA_SOURCES["q1"],
        calculation="Count of cleaned delivered orders",
        table=df
    )
def answer_profitability(parsed):

    city = parsed["city"]
    band = parsed["hour_band"] or "Night"
    ranking = parsed["ranking"]
    question = parsed["normalized_question"]

    df = load_dataset("city_hour").copy()

    if band in ["Day", "Night"]:
        df = df[df["hour_band"] == band]

    if city:
        df = df[df["city"] == city]

    use_total = contains_any(
        question,
        ["total loss", "total losses", "total profit",
         "total margin", "total contribution margin"]
    )

    metric = "total_cm" if use_total else "cm_per_order"

    if ranking:

        summary = (
            df.groupby("city", as_index=False)
            .agg(
                total_orders=("total_orders", "sum"),
                total_cm=("total_cm", "sum")
            )
        )

        summary["cm_per_order"] = (
            summary["total_cm"] /
            summary["total_orders"]
        )

        summary = summary.sort_values(
            metric,
            ascending=(ranking == "lowest")
        )

        row = summary.iloc[0]

        value = row[metric]

        unit = "" if use_total else " per order"

        return create_answer(
            answer=(
                f"{row['city']} has the {ranking} "
                f"{band.lower()} contribution margin: "
                f"{format_currency(value)}{unit}."
            ),
            source=DATA_SOURCES["city_hour"],
            calculation=(
                "Sum of contribution margin"
                if use_total else
                "Total contribution margin / delivered orders"
            ),
            table=summary,
            interpretation=(
                "Negative contribution margin indicates "
                "loss-making operations after applicable fixed costs."
            )
        )

    total_cm = df["total_cm"].sum()
    total_orders = df["total_orders"].sum()

    cm_per_order = total_cm / total_orders

    return create_answer(
        answer=(
            f"{city or 'All cities'} — {band} operations: "
            f"total contribution margin is "
            f"{format_currency(total_cm)}, with "
            f"{format_currency(cm_per_order)} per order "
            f"during the post-launch period."
        ),
        source=DATA_SOURCES["city_hour"],
        calculation=(
            "Net revenue - variable costs - applicable fixed costs"
        ),
        table=df,
        interpretation=(
            "Operations are loss-making."
            if total_cm < 0 else
            "Operations have positive contribution margin."
        )
    )
def answer_revenue(parsed):

    city = parsed["city"]
    band = parsed["hour_band"]
    ranking = parsed["ranking"]
    question = parsed["normalized_question"]

    df = load_dataset("city_hour").copy()

    if city:
        df = df[df["city"] == city]

    if band in ["Day", "Night"]:
        df = df[df["hour_band"] == band]

    if contains_any(question, ["net revenue"]):
        metric = "net_revenue"
        label = "net revenue"

    elif contains_any(question, ["gross gmv"]):
        metric = "gross_gmv"
        label = "gross GMV"

    elif contains_any(question, ["revenue"]):
        metric = "net_revenue"
        label = "net revenue"

    else:
        metric = "net_gmv"
        label = "net GMV"

    scope = band if band in ["Day", "Night"] else "All hours"

    if ranking:

        summary = (
            df.groupby("city", as_index=False)[metric]
            .sum()
            .sort_values(
                metric,
                ascending=(ranking == "lowest")
            )
        )

        row = summary.iloc[0]

        return create_answer(
            answer=(
                f"{row['city']} has the {ranking} "
                f"{label} of "
                f"{format_currency(row[metric])} "
                f"during the post-launch period ({scope})."
            ),
            source=DATA_SOURCES["city_hour"],
            calculation=f"Sum of {label} by city",
            table=summary
        )

    total = df[metric].sum()

    return create_answer(
        answer=(
            f"{city or 'All cities'} — {scope}: "
            f"post-launch {label} is "
            f"{format_currency(total)}."
        ),
        source=DATA_SOURCES["city_hour"],
        calculation=f"Sum of {label} for selected scope",
        table=df
    )
def answer_aov(parsed):

    city = parsed["city"]
    band = parsed["hour_band"]
    ranking = parsed["ranking"]

    df = load_dataset("city_hour").copy()

    if city:
        df = df[df["city"] == city]

    if band in ["Day", "Night"]:
        df = df[df["hour_band"] == band]

    group_column = "city" if ranking else "hour_band"

    summary = (
        df.groupby(group_column, as_index=False)
        .agg(
            total_orders=("total_orders", "sum"),
            gross_gmv=("gross_gmv", "sum")
        )
    )

    summary["aov"] = (
        summary["gross_gmv"] /
        summary["total_orders"]
    )

    if ranking:

        summary = summary.sort_values(
            "aov",
            ascending=(ranking == "lowest")
        )

        row = summary.iloc[0]

        answer = (
            f"{row['city']} has the {ranking} "
            f"post-launch AOV of "
            f"{format_currency(row['aov'])} "
            f"({band or 'All hours'})."
        )

    else:

        answer = "; ".join(
            f"{row['hour_band']} AOV: "
            f"{format_currency(row['aov'])}"
            for _, row in summary.iterrows()
        )

        answer = (
            f"{city or 'All cities'} — "
            f"Post-launch: {answer}."
        )

    return create_answer(
        answer=answer,
        source=DATA_SOURCES["city_hour"],
        calculation="Gross GMV / delivered orders",
        table=summary
    )
def answer_delivery(parsed):

    if parsed["city"] or parsed["ranking"]:

        return create_answer(
            "City-level delivery performance is "
            "not currently supported.",
            status="unsupported"
        )

    band = parsed["hour_band"]

    df = load_dataset("q5").copy()

    if band in ["Day", "Night"]:
        df = df[df["hour_band"] == band]

    answer = "; ".join(
        f"{row['hour_band']}: "
        f"{format_percentage(row['on_time_rate_pct'])} "
        f"on-time deliveries, "
        f"{row['avg_delivery_minutes']:.2f} minutes "
        f"average delivery time"
        for _, row in df.iterrows()
    )

    return create_answer(
        answer=f"Post-launch delivery performance — {answer}.",
        source=DATA_SOURCES["q5"],
        calculation=(
            "Orders delivered within promised time "
            "/ delivered orders × 100"
        ),
        table=df,
        interpretation=(
            "Night deliveries have a higher on-time rate "
            "but longer promised and actual delivery times. "
            "A higher on-time rate does not necessarily "
            "indicate faster delivery."
        )
    )
def answer_refund(parsed):

    if parsed["city"] or parsed["ranking"]:

        return create_answer(
            "City-level refund queries are "
            "not currently supported.",
            status="unsupported"
        )

    band = parsed["hour_band"]

    df = load_dataset("q9").copy()

    if band in ["Day", "Night"]:
        df = df[df["hour_band"] == band]

    answer = "; ".join(
        f"{row['hour_band']} refund rate: "
        f"{format_percentage(row['refund_rate_pct'])}"
        for _, row in df.iterrows()
    )

    return create_answer(
        answer=f"Post-launch: {answer}.",
        source=DATA_SOURCES["q9"],
        calculation="Total refund amount / gross GMV × 100",
        table=df,
        interpretation=(
            "Refunds reduce realized GMV. "
            "Night operations have a higher GMV-based "
            "refund rate than daytime operations."
        )
    )
# =====================================================
# RETENTION, DATA QUALITY, BREAK-EVEN AND EXPERIMENT
# =====================================================

def answer_retention(parsed):

    if parsed["city"] or parsed["hour_band"] in ["Day", "Both"]:

        return create_answer(
            "Retention analysis is currently available "
            "only for nighttime customers across all cities.",
            status="unsupported"
        )

    df = load_dataset("q8")
    row = df.iloc[0]

    return create_answer(
        answer=(
            f"The nighttime repeat customer rate is "
            f"{format_percentage(row['repeat_rate_pct'])}. "
            f"Out of {format_number(row['total_night_customers'])} "
            f"night customers, "
            f"{format_number(row['repeat_customers'])} "
            f"placed at least two night orders."
        ),
        source=DATA_SOURCES["q8"],
        calculation=(
            "Customers with at least two night orders / "
            "customers with at least one night order × 100"
        ),
        table=df,
        interpretation=(
            "The observed repeat rate indicates recurring "
            "nighttime usage, but does not establish "
            "long-term habit formation."
        )
    )


def answer_data_quality(parsed):

    question = parsed["normalized_question"]

    if contains_any(question, ["duplicate", "duplicates"]):

        df = load_dataset("q10")
        row = df.iloc[0]

        return create_answer(
            answer=(
                f"{format_number(row['duplicate_rows_removed'])} "
                f"duplicate rows were removed during cleaning."
            ),
            source=DATA_SOURCES["q10"],
            calculation=(
                "Raw row count minus unique order IDs, "
                "validated after city and timestamp normalization"
            ),
            table=df
        )

    if contains_any(question, ["utc"]):

        df = load_dataset("q11")
        row = df.iloc[0]

        return create_answer(
            answer=(
                f"{format_number(row['raw_utc_rows'])} "
                f"raw order rows contained UTC timestamps."
            ),
            source=DATA_SOURCES["q11"],
            calculation="Count of raw UTC timestamp rows",
            table=df,
            interpretation=(
                "UTC timestamps were converted to IST "
                "before identifying nighttime orders."
            )
        )

    df = pd.read_csv(
        PROCESSED_DIR / "data_quality_audit.csv"
    )

    return create_answer(
        answer=(
            "The data quality audit documents missing values, "
            "city standardization, timestamp conversion, "
            "duplicate removal, test order exclusion "
            "and refund reconciliation."
        ),
        source="data_quality_audit.csv",
        calculation="Before-and-after data quality audit",
        table=df
    )


def answer_break_even(parsed):

    import math

    city = parsed["city"]
    ranking = parsed["ranking"]

    if parsed["hour_band"] in ["Day", "Both"]:

        return create_answer(
            "Break-even analysis is available for "
            "nighttime operations only.",
            status="unsupported"
        )

    df = load_dataset("break_even").copy()

    if city:

        df = df[df["city"] == city]
        row = df.iloc[0]

        return create_answer(
            answer=(
                f"{city} requires "
                f"{format_number(row['break_even_orders'])} "
                f"night orders over eight weeks to break even. "
                f"This requires "
                f"{format_number(row['additional_orders_required'])} "
                f"additional orders, or "
                f"{format_percentage(row['required_growth_pct'])} "
                f"demand growth."
            ),
            source=DATA_SOURCES["break_even"],
            calculation=(
                "Fixed operating costs / "
                "contribution margin before fixed costs per order"
            ),
            table=df
        )

    if ranking:

        df = df.sort_values(
            "required_growth_pct",
            ascending=(ranking == "lowest")
        )

        row = df.iloc[0]

        return create_answer(
            answer=(
                f"{row['city']} has the {ranking} "
                f"required demand growth to break even: "
                f"{format_percentage(row['required_growth_pct'])}."
            ),
            source=DATA_SOURCES["break_even"],
            calculation=(
                "Additional required orders / current orders × 100"
            ),
            table=df
        )

    city_df = load_dataset("city_night")

    current_orders = city_df["total_orders"].sum()
    total_fixed = city_df["fixed_cost"].sum()
    cm_before_fixed = city_df["cm_before_fixed"].sum()

    average_cm = cm_before_fixed / current_orders

    required_orders = math.ceil(
        total_fixed / average_cm
    )

    additional_orders = required_orders - current_orders

    growth_pct = (
        additional_orders / current_orders
    ) * 100

    return create_answer(
        answer=(
            f"Night operations require "
            f"{format_number(required_orders)} orders "
            f"over eight weeks to break even, compared with "
            f"{format_number(current_orders)} actual orders. "
            f"An additional "
            f"{format_number(additional_orders)} orders "
            f"({format_percentage(growth_pct)} growth) "
            f"are required."
        ),
        source=DATA_SOURCES["city_night"],
        calculation=(
            "Total fixed costs / weighted average "
            "contribution margin before fixed costs per order"
        ),
        table=df,
        interpretation=(
            "This assumes constant unit economics, "
            "fixed operating costs and city demand mix."
        )
    )


def answer_experiment(parsed):

    if parsed["city"] or parsed["hour_band"] in ["Day", "Both"]:

        return create_answer(
            "This experiment summary covers nighttime "
            "customers across all four cities.",
            status="unsupported"
        )

    df = load_dataset("experiment").copy()
    tests = load_dataset("experiment_tests").copy()

    control = df[
        df["experiment_group"] == "control"
    ].iloc[0]

    treatment = df[
        df["experiment_group"] == "free_delivery"
    ].iloc[0]

    control_orders = control["orders_per_assigned_user"]
    treatment_orders = treatment["orders_per_assigned_user"]

    lift = (
        treatment_orders / control_orders - 1
    ) * 100

    control_cm = control["cm_before_fixed_per_user"]
    treatment_cm = treatment["cm_before_fixed_per_user"]

    cm_change = (
        treatment_cm / control_cm - 1
    ) * 100

    conversion_difference = (
        treatment["conversion_rate_pct"]
        - control["conversion_rate_pct"]
    )

    answer = (
        f"Free delivery increased night orders per "
        f"assigned user from {control_orders:.4f} "
        f"to {treatment_orders:.4f}, representing "
        f"a {format_percentage(lift)} lift. "
        f"Observed conversion increased by "
        f"{conversion_difference:.2f} percentage points, "
        f"but this difference was not statistically significant. "
        f"However, contribution margin before fixed "
        f"costs per assigned user changed by "
        f"{format_percentage(cm_change)}."
    )

    return create_answer(
        answer=answer,
        source=(
            DATA_SOURCES["experiment"] + "; " +
            DATA_SOURCES["experiment_tests"]
        ),
        calculation=(
            "Intent-to-treat comparison using all assigned "
            "customers, including zero-order customers"
        ),
        table=tests,
        interpretation=(
            "The experiment demonstrates statistically "
            "significant demand growth but a statistically "
            "significant deterioration in contribution "
            "margin before fixed costs per assigned user. "
            "Blanket free delivery is therefore not recommended."
        )
    )

# =====================================================
# NOVELTY, SPILLOVER, FORECASTING AND BUSINESS STRATEGY
# =====================================================

def answer_novelty(parsed):

    if parsed["city"] or parsed["hour_band"] in ["Day", "Both"]:

        return create_answer(
            "Novelty analysis is available for overall "
            "nighttime experiment performance.",
            status="unsupported"
        )

    df = load_dataset("novelty").copy()

    df = df.sort_values("experiment_week")

    first_week = df.iloc[0]
    last_week = df.iloc[-1]

    first_lift = first_week["lift_pct"]
    last_lift = last_week["lift_pct"]

    decline = first_lift - last_lift

    return create_answer(
        answer=(
            f"The free delivery demand lift declined from "
            f"{format_percentage(first_lift)} in week 1 "
            f"to {format_percentage(last_lift)} in week 8. "
            f"This represents a decline of "
            f"{decline:.2f} percentage points."
        ),
        source=DATA_SOURCES["novelty"],
        calculation=(
            "Weekly treatment orders per assigned user / "
            "control orders per assigned user - 1, "
            "expressed as a percentage"
        ),
        table=df,
        interpretation=(
            "The declining treatment effect is consistent "
            "with a novelty effect wearing off. "
            "However, this does not independently establish "
            "the underlying behavioral mechanism or "
            "long-term habit formation."
        )
    )


def answer_spillover(parsed):

    if parsed["city"]:

        return create_answer(
            "City-specific daytime spillover analysis "
            "is not currently supported.",
            status="unsupported"
        )

    question = parsed["normalized_question"]

    if contains_any(
        question,
        ["free delivery", "experiment", "treatment"]
    ):

        df = load_dataset("financial_offset").copy()

        row = df.iloc[0]

        return create_answer(
            answer=(
                f"Estimated incremental daytime contribution "
                f"margin was "
                f"{format_currency(row['incremental_day_cm'])}. "
                f"This offset "
                f"{format_percentage(row['night_loss_offset_pct'])} "
                f"of the incremental nighttime loss. "
                f"Combined incremental contribution margin "
                f"before night fixed costs remained "
                f"{format_currency(row['combined_incremental_cm'])} "
                f"using the {row['method']} method."
            ),
            source=(
                DATA_SOURCES["financial_offset"] + "; " +
                DATA_SOURCES["spillover"]
            ),
            calculation=(
                "Incremental daytime CM plus "
                "incremental nighttime CM before fixed costs"
            ),
            table=df,
            interpretation=(
                "Daytime financial benefits partially offset "
                "nighttime losses, but the combined point "
                "estimate remains negative. "
                "Statistical evidence varies by estimation "
                "method, so the daytime benefit should "
                "not be treated as conclusive."
            )
        )

    df = load_dataset("daytime").copy()

    adopter = df[
        df["customer_segment"] == "Night Adopter"
    ].iloc[0]

    non_adopter = df[
        df["customer_segment"] == "Non-Adopter"
    ].iloc[0]

    return create_answer(
        answer=(
            f"Daytime order volume changed by "
            f"{format_percentage(adopter['order_growth_pct'])} "
            f"among night adopters and "
            f"{format_percentage(non_adopter['order_growth_pct'])} "
            f"among non-adopters."
        ),
        source=DATA_SOURCES["daytime"],
        calculation=(
            "(Post-launch daytime orders - "
            "pre-launch daytime orders) / "
            "pre-launch daytime orders × 100"
        ),
        table=df,
        interpretation=(
            "The observed difference does not establish "
            "causal daytime cannibalization. "
            "Night adoption is self-selected, and the "
            "difference in customer-level order changes "
            "was not statistically significant."
        )
    )


def answer_forecast(parsed):

    if parsed["city"] or parsed["hour_band"] in ["Day", "Both"]:

        return create_answer(
            "Forecasts are currently available for overall "
            "nighttime operations across all cities.",
            status="unsupported"
        )

    df = load_dataset("forecast_financials").copy()

    total_orders = df["forecast_orders"].sum()

    total_gmv = df["projected_gmv"].sum()

    total_cm = df["projected_cm"].sum()

    cm_per_order = total_cm / total_orders

    weekly_orders = df["forecast_orders"].mean()

    model = df["model"].iloc[0]

    start_date = df["week_start"].min()

    end_date = df["week_end"].max()

    return create_answer(
        answer=(
            f"The {model} forecasting model projects "
            f"{format_number(total_orders)} night orders "
            f"over four weeks, averaging "
            f"{format_number(weekly_orders)} orders per week. "
            f"Projected gross GMV is "
            f"{format_currency(total_gmv)}, "
            f"with contribution margin of "
            f"{format_currency(total_cm)} "
            f"({format_currency(cm_per_order)} per order). "
            f"Forecast period: {start_date} to {end_date}."
        ),
        source=DATA_SOURCES["forecast_financials"],
        calculation=(
            "Forecast orders × historical contribution "
            "margin before fixed costs per order "
            "- projected fixed operating costs"
        ),
        table=df,
        interpretation=(
            "The forecast remains loss-making under "
            "unchanged operating assumptions. "
            "Only eight historical weeks and four "
            "backtesting folds were available. "
            "This is a historical-cutoff forecast, "
            "not a live forecast from today's date."
        )
    )


def answer_strategy(parsed):

    if parsed["city"] or parsed["hour_band"] == "Day":

        return create_answer(
            "The strategy recommendation covers the "
            "overall Night Owl programme.",
            status="unsupported"
        )

    df = load_dataset("city_night").copy()

    df = df.sort_values(
        "cm_per_order",
        ascending=False
    )

    total_cm = df["total_cm"].sum()

    total_orders = df["total_orders"].sum()

    cm_per_order = total_cm / total_orders

    best_city = df.iloc[0]

    worst_city = df.iloc[-1]

    return create_answer(
        answer=(
            "Recommendation: selectively continue Night Owl "
            "rather than expanding it across all cities. "
            f"Overall nighttime contribution margin was "
            f"{format_currency(total_cm)}, equivalent to "
            f"{format_currency(cm_per_order)} per order. "
            f"{best_city['city']} is closest to profitability, "
            f"while {worst_city['city']} has the weakest "
            f"per-order economics."
        ),
        source=(
            DATA_SOURCES["city_night"] + "; " +
            DATA_SOURCES["break_even"] + "; " +
            DATA_SOURCES["experiment_tests"] + "; " +
            DATA_SOURCES["forecast_financials"]
        ),
        calculation=(
            "Combined assessment of city profitability, "
            "break-even demand, experimental results "
            "and forecast financial performance"
        ),
        table=df[
            [
                "city",
                "total_orders",
                "total_cm",
                "cm_per_order"
            ]
        ],
        interpretation=(
            "Prioritize Bengaluru for controlled continuation. "
            "Optimize Mumbai before expansion. "
            "Consider reducing or suspending nighttime "
            "operations in Hyderabad and Gurugram. "
            "Replace blanket free delivery with targeted "
            "incentives and evaluate incremental profitability."
        )
    )
# =====================================================
# AUTOMATIC QUESTION ROUTING
# =====================================================

ANSWER_HANDLERS = {
    "demand": answer_demand,
    "profitability": answer_profitability,
    "revenue": answer_revenue,
    "aov": answer_aov,
    "delivery": answer_delivery,
    "refund": answer_refund,
    "retention": answer_retention,
    "data_quality": answer_data_quality,
    "break_even": answer_break_even,
    "experiment": answer_experiment,
    "novelty": answer_novelty,
    "spillover": answer_spillover,
    "forecast": answer_forecast,
    "strategy": answer_strategy
}


SAMPLE_QUESTIONS = [
    "How many delivered orders were placed?",
    "How many night orders were placed?",
    "What percentage of orders were night orders?",
    "Which city has the worst night profitability?",
    "What is the night margin in Bangalore?",
    "Which city has the highest net GMV?",
    "Compare day and night AOV",
    "Compare day and night on-time delivery",
    "Compare day and night refund rates",
    "What is the night repeat customer rate?",
    "How many duplicates were removed?",
    "How many UTC timestamps were present?",
    "How many night orders are needed to break even?",
    "Did free delivery increase demand?",
    "Did free delivery improve profitability?",
    "Did the novelty effect decline?",
    "Does nighttime adoption affect daytime ordering?",
    "Does free delivery improve daytime profitability?",
    "What is the projected four-week loss?",
    "Should Zippto continue Night Owl?"
]


def ask_question(question):

    if not isinstance(question, str) or not question.strip():

        return create_answer(
            "Please enter a business question.",
            status="unsupported"
        )

    parsed = interpret_question(question)

    normalized = parsed["normalized_question"]

    # Detect multiple-city questions
    mentioned_cities = [
        city
        for city, aliases in CITY_ALIASES.items()
        if contains_any(normalized, aliases)
    ]

    if len(mentioned_cities) > 1:

        return create_answer(
            "Multiple-city comparisons are not currently "
            "supported. Please ask about one city at a time.",
            status="unsupported"
        )

    # Prevent unsupported historical time filters
    if contains_any(
        normalized,
        ["pre launch", "before launch", "yesterday",
         "today", "last month", "last week"]
    ):

        return create_answer(
            "This question uses a time filter that is not "
            "supported by the current question engine. "
            "Please ask about the historical analysis period.",
            status="unsupported"
        )

    # Route weekly treatment-lift questions
    if (
        contains_any(normalized, ["week", "weekly"])
        and contains_any(
            normalized,
            ["lift", "treatment effect", "free delivery"]
        )
    ):

        parsed["intent"] = "novelty"

    # Route night adoption and daytime questions
    elif (
        contains_any(normalized, ["adoption", "adopters"])
        and contains_any(normalized, ["daytime", "day"])
    ):

        parsed["intent"] = "spillover"

    # Strategy questions should not be mistaken
    # for historical profitability questions
    elif contains_any(
        normalized,
        ["should", "recommendation", "recommend",
         "strategy", "shut down"]
    ):

        parsed["intent"] = "strategy"

    intent = parsed["intent"]

    handler = ANSWER_HANDLERS.get(intent)

    if handler is None:

        return create_answer(
            answer=(
                "I could not identify a supported business "
                "question. Try asking about demand, GMV, "
                "profitability, delivery performance, "
                "retention, experiments or forecasting."
            ),
            status="unsupported"
        )

    try:

        result = handler(parsed)

        result["intent"] = intent

        result["parsed_question"] = parsed

        return result

    except Exception as error:

        return create_answer(
            answer=(
                "The requested analysis could not be completed. "
                "Please check the underlying dataset or "
                "try another supported question."
            ),
            interpretation=str(error),
            status="error"
        )