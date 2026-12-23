import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import io
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Zippto | Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

# ==================================================
# 2. DATA LOADING AND CACHING
# ==================================================

# ==================================================
# DATA LOADING — LOCAL AND CLOUD
# ==================================================

@st.cache_data(show_spinner="Loading Zippto dataset...")
def load_data():

    local_path = (
        BASE_DIR / "processed/dashboard_orders.parquet"
    )

    # Local execution
    if local_path.exists():

        orders = pd.read_parquet(local_path)

    # Streamlit Cloud execution
    else:

        credentials = (
            service_account.Credentials
            .from_service_account_info(
                dict(st.secrets["gcp_service_account"]),
                scopes=[
                    "https://www.googleapis.com/auth/drive.readonly"
                ]
            )
        )

        drive_service = build(
            "drive",
            "v3",
            credentials=credentials,
            cache_discovery=False
        )

        file_id = st.secrets["drive"]["file_id"]

        request = drive_service.files().get_media(
            fileId=file_id
        )

        buffer = io.BytesIO()

        downloader = MediaIoBaseDownload(
            buffer,
            request
        )

        done = False

        while not done:
            status, done = downloader.next_chunk()

        buffer.seek(0)

        orders = pd.read_parquet(buffer)

    # Normalize datetime columns
    orders["created_at_ist"] = pd.to_datetime(
        orders["created_at_ist"]
    )

    orders["order_date"] = pd.to_datetime(
        orders["order_date"]
    )

    # Load aggregated store economics
    store_night = pd.read_csv(
        BASE_DIR / "processed/store_night_economics.csv",
        parse_dates=["order_date"]
    )

    return orders, store_night


orders, store_night = load_data()

# ==================================================
# 3. DASHBOARD HEADER
# ==================================================

st.title("🌙 Zippto Night Owl Analytics")

st.caption(
    "Executive Performance Dashboard | "
    "03 Aug - 22 Nov 2026 | All times in IST"
)

# ==================================================
# 4. SIDEBAR FILTERS
# ==================================================

st.sidebar.title("Dashboard Filters")

selected_cities = st.sidebar.multiselect(
    "Select City",
    options=sorted(orders["city"].unique()),
    default=sorted(orders["city"].unique())
)

selected_hour_bands = st.sidebar.multiselect(
    "Select Hour Band",
    options=["Day", "Night"],
    default=["Night"]
)

selected_weeks = st.sidebar.slider(
    "Select Week Range",
    min_value=1,
    max_value=16,
    value=(9, 16)
)

selected_groups = st.sidebar.multiselect(
    "Select Experiment Group",
    options=["control", "free_delivery"],
    default=["control", "free_delivery"]
)

st.sidebar.divider()

st.sidebar.info(
    "Night hours: 00:00–04:00 IST\n\n"
    "Launch date: 28 September 2026\n\n"
    "Weeks 1–8: Pre-launch\n\n"
    "Weeks 9–16: Post-launch"
)

# ==================================================
# 5. APPLY FILTERS
# ==================================================

filtered_orders = orders[
    (orders["city"].isin(selected_cities)) &
    (orders["hour_band"].isin(selected_hour_bands)) &
    (orders["week_number"].between(
        selected_weeks[0],
        selected_weeks[1]
    )) &
    (orders["experiment_group"].isin(selected_groups))
].copy()

# ==================================================
# 6. HELPER FUNCTION - INDIAN CURRENCY FORMAT
# ==================================================

def format_inr(value):

    sign = "-" if value < 0 else ""
    value = abs(value)

    if value >= 10000000:
        return f"{sign}₹{value / 10000000:,.2f} Cr"

    elif value >= 100000:
        return f"{sign}₹{value / 100000:,.2f} L"

    else:
        return f"{sign}₹{value:,.2f}"

# ==================================================
# 7. HANDLE EMPTY FILTER SELECTIONS
# ==================================================

if filtered_orders.empty:

    st.warning(
        "No orders match the selected filters. "
        "Please adjust your selections."
    )

    st.stop()

# ==================================================
# 8. EXECUTIVE KPI CALCULATIONS
# ==================================================

total_orders = len(filtered_orders)

gross_gmv = filtered_orders["gmv"].sum()

net_gmv = filtered_orders["net_gmv"].sum()

total_cm = filtered_orders["contribution_margin"].sum()

unique_customers = filtered_orders["customer_id"].nunique()

total_refunds = filtered_orders["refund_amount"].sum()

# Average order value

aov = gross_gmv / total_orders

# Contribution margin per order

cm_per_order = total_cm / total_orders

# Repeat customer rate

customer_order_counts = (
    filtered_orders.groupby("customer_id")
    .size()
)

repeat_customers = (
    customer_order_counts >= 2
).sum()

repeat_rate = (
    repeat_customers / unique_customers * 100
    if unique_customers > 0
    else 0
)

# On-time delivery rate

on_time_rate = (
    (
        filtered_orders["delivered_minutes"] <=
        filtered_orders["promised_minutes"]
    ).mean() * 100
)

# ==================================================
# 9. EXECUTIVE KPI DISPLAY
# ==================================================

st.subheader("Executive Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Delivered Orders",
    f"{total_orders:,}"
)

col2.metric(
    "Gross GMV",
    format_inr(gross_gmv)
)

col3.metric(
    "Average Order Value",
    f"₹{aov:,.2f}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "CM per Order",
    format_inr(cm_per_order)
)

col5.metric(
    "Repeat Customer Rate",
    f"{repeat_rate:.2f}%"
)

col6.metric(
    "On-time Delivery Rate",
    f"{on_time_rate:.2f}%"
)

st.divider()

# ==================================================
# 10. ADDITIONAL FINANCIAL KPIs
# ==================================================

col7, col8, col9 = st.columns(3)

col7.metric(
    "Total Contribution Margin",
    format_inr(total_cm)
)

col8.metric(
    "Net GMV After Refunds",
    format_inr(net_gmv)
)

col9.metric(
    "Unique Customers",
    f"{unique_customers:,}"
)

st.caption(
    "Repeat rate measures customers with at least "
    "two delivered orders within the selected filters. "
    "Contribution margin includes allocated night-store "
    "fixed costs."
)

# ==================================================
# 11. PROFITABILITY INDICATORS
# ==================================================

if total_cm < 0:

    st.error(
        f"Profitability Alert: Selected orders "
        f"generated an allocated contribution loss of "
        f"{format_inr(abs(total_cm))}."
    )

elif total_cm > 0:

    st.success(
        f"Selected orders generated a positive "
        f"allocated contribution margin of "
        f"{format_inr(total_cm)}."
    )

else:

    st.info(
        "Selected orders are at contribution break-even."
    )
# ==================================================
# DEMAND AND REVENUE ANALYSIS
# ==================================================

st.divider()

st.header("Demand & Revenue Analysis")

# Consistent city colors

city_colors = {
    "Bengaluru": "#818CF8",
    "Mumbai": "#2DD4BF",
    "Gurugram": "#FBBF24",
    "Hyderabad": "#F472B6"
}

# --------------------------------------------------
# WEEKLY PERFORMANCE
# --------------------------------------------------

weekly_data = (
    filtered_orders.groupby(
        ["week_number", "city"],
        as_index=False
    )
    .agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        total_cm=("contribution_margin", "sum")
    )
    .sort_values("week_number")
)

weekly_data["cm_per_order"] = (
    weekly_data["total_cm"] /
    weekly_data["total_orders"]
)

chart1, chart2 = st.columns(2)

# Weekly orders

fig_weekly_orders = px.line(
    weekly_data,
    x="week_number",
    y="total_orders",
    color="city",
    markers=True,
    color_discrete_map=city_colors,
    title="Weekly Order Trends",
    labels={
        "week_number": "Week",
        "total_orders": "Delivered Orders",
        "city": "City"
    }
)

fig_weekly_orders.update_xaxes(dtick=1)

chart1.plotly_chart(
    fig_weekly_orders,
    use_container_width=True
)

# Weekly GMV

fig_weekly_gmv = px.bar(
    weekly_data,
    x="week_number",
    y="gross_gmv",
    color="city",
    color_discrete_map=city_colors,
    title="Weekly Gross GMV",
    labels={
        "week_number": "Week",
        "gross_gmv": "Gross GMV (INR)",
        "city": "City"
    }
)

fig_weekly_gmv.update_xaxes(dtick=1)

chart2.plotly_chart(
    fig_weekly_gmv,
    use_container_width=True
)

# --------------------------------------------------
# HOURLY DEMAND
# --------------------------------------------------

hourly_data = (
    filtered_orders.groupby(
        ["order_hour", "city"],
        as_index=False
    )
    .agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum")
    )
    .sort_values("order_hour")
)

fig_hourly = px.bar(
    hourly_data,
    x="order_hour",
    y="total_orders",
    color="city",
    barmode="stack",
    color_discrete_map=city_colors,
    title="Order Demand by Hour (IST)",
    labels={
        "order_hour": "Hour of Day",
        "total_orders": "Delivered Orders",
        "city": "City"
    }
)

fig_hourly.update_xaxes(dtick=1)

st.plotly_chart(
    fig_hourly,
    use_container_width=True
)

# ==================================================
# CITY PERFORMANCE
# ==================================================

st.divider()

st.header("City Performance")

city_data = (
    filtered_orders.groupby(
        "city",
        as_index=False
    )
    .agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        total_cm=("contribution_margin", "sum"),
        total_refunds=("refund_amount", "sum")
    )
)

city_data["aov"] = (
    city_data["gross_gmv"] /
    city_data["total_orders"]
)

city_data["cm_per_order"] = (
    city_data["total_cm"] /
    city_data["total_orders"]
)

city_data["refund_rate_pct"] = (
    city_data["total_refunds"] /
    city_data["gross_gmv"] * 100
)

chart3, chart4 = st.columns(2)

# City-wise order volume

fig_city_orders = px.bar(
    city_data.sort_values("total_orders"),
    x="total_orders",
    y="city",
    orientation="h",
    color="city",
    color_discrete_map=city_colors,
    text="total_orders",
    title="Delivered Orders by City",
    labels={
        "total_orders": "Delivered Orders",
        "city": "City"
    }
)

fig_city_orders.update_traces(
    texttemplate="%{x:,.0f}",
    textposition="auto"
)

fig_city_orders.update_layout(
    showlegend=False
)

chart3.plotly_chart(
    fig_city_orders,
    use_container_width=True
)

# City-wise profitability

city_data["profitability"] = np.where(
    city_data["cm_per_order"] >= 0,
    "Positive",
    "Negative"
)

fig_city_cm = px.bar(
    city_data.sort_values("cm_per_order"),
    x="cm_per_order",
    y="city",
    orientation="h",
    color="profitability",
    color_discrete_map={
        "Positive": "#22C55E",
        "Negative": "#EF4444"
    },
    text="cm_per_order",
    title="Contribution Margin per Order by City",
    labels={
        "cm_per_order": "CM per Order (INR)",
        "city": "City"
    }
)

fig_city_cm.update_traces(
    texttemplate="₹%{x:,.2f}",
    textposition="auto"
)

fig_city_cm.update_layout(
    showlegend=False
)

fig_city_cm.add_vline(
    x=0,
    line_dash="dash",
    line_color="gray"
)

chart4.plotly_chart(
    fig_city_cm,
    use_container_width=True
)

# --------------------------------------------------
# CITY PERFORMANCE TABLE
# --------------------------------------------------

st.subheader("City Performance Summary")

city_display = city_data[
    [
        "city",
        "total_orders",
        "gross_gmv",
        "net_gmv",
        "aov",
        "total_cm",
        "cm_per_order",
        "refund_rate_pct"
    ]
].copy()

city_display = city_display.sort_values(
    "cm_per_order",
    ascending=False
)

city_display.columns = [
    "City",
    "Delivered Orders",
    "Gross GMV (INR)",
    "Net GMV (INR)",
    "AOV (INR)",
    "Total CM (INR)",
    "CM per Order (INR)",
    "Refund Rate (%)"
]

st.dataframe(
    city_display.round(2),
    use_container_width=True,
    hide_index=True
)

# ==================================================
# CONTRIBUTION MARGIN WATERFALL
# ==================================================

st.divider()

st.header("Contribution Margin Breakdown")

total_net_revenue = (
    filtered_orders["net_revenue"].sum()
)

total_rider_cost = (
    filtered_orders["rider_cost"].sum()
)

total_packaging_cost = (
    filtered_orders["packaging_cost"].sum()
)

total_fixed_cost = (
    filtered_orders["allocated_fixed_cost"].sum()
)

calculated_cm = (
    total_net_revenue
    - total_rider_cost
    - total_packaging_cost
    - total_fixed_cost
)

fig_waterfall = go.Figure(
    go.Waterfall(
        orientation="v",

        measure=[
            "absolute",
            "relative",
            "relative",
            "relative",
            "total"
        ],

        x=[
            "Net Revenue",
            "Rider Cost",
            "Packaging Cost",
            "Night Store Cost",
            "Contribution Margin"
        ],

        y=[
            total_net_revenue,
            -total_rider_cost,
            -total_packaging_cost,
            -total_fixed_cost,
            0
        ],

        text=[
            format_inr(total_net_revenue),
            format_inr(-total_rider_cost),
            format_inr(-total_packaging_cost),
            format_inr(-total_fixed_cost),
            format_inr(calculated_cm)
        ],

        textposition="outside",

        increasing={
            "marker": {"color": "#22C55E"}
        },

        decreasing={
            "marker": {"color": "#EF4444"}
        },

        totals={
            "marker": {
                "color": (
                    "#EF4444"
                    if calculated_cm < 0
                    else "#22C55E"
                )
            }
        },

        connector={
            "line": {"color": "#94A3B8"}
        }
    )
)

fig_waterfall.update_layout(
    title="From Net Revenue to Contribution Margin",
    yaxis_title="Amount (INR)",
    showlegend=False,
    height=450
)

st.plotly_chart(
    fig_waterfall,
    use_container_width=True
)

st.caption(
    "Costs reflect the selected orders, including "
    "allocated night-store fixed costs. "
    "Experiment-group profitability is not "
    "standalone operating profitability."
)

if not np.isclose(calculated_cm, total_cm):

    st.error(
        "Contribution margin reconciliation failed."
    )

# ==================================================
# DAY VS NIGHT UNIT ECONOMICS
# ==================================================

st.divider()

st.header("Day vs Night Unit Economics")

# Compare both hour bands regardless of the
# selected hour-band filter.

comparison_orders = orders[
    (orders["city"].isin(selected_cities)) &
    (orders["week_number"].between(
        selected_weeks[0],
        selected_weeks[1]
    )) &
    (orders["experiment_group"].isin(selected_groups))
].copy()

band_summary = (
    comparison_orders.groupby(
        "hour_band",
        as_index=False
    )
    .agg(
        total_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        fixed_cost=("allocated_fixed_cost", "sum"),
        total_cm=("contribution_margin", "sum")
    )
)

band_summary["aov"] = (
    band_summary["gross_gmv"] /
    band_summary["total_orders"]
)

band_summary["cm_per_order"] = (
    band_summary["total_cm"] /
    band_summary["total_orders"]
)

band_summary["rider_cost_per_order"] = (
    band_summary["rider_cost"] /
    band_summary["total_orders"]
)

band_summary["fixed_cost_per_order"] = (
    band_summary["fixed_cost"] /
    band_summary["total_orders"]
)

st.caption(
    "This comparison includes both Day and Night "
    "while respecting city, week and experiment filters."
)

fig_band_cm = px.bar(
    band_summary,
    x="hour_band",
    y="cm_per_order",
    color="hour_band",
    color_discrete_map={
        "Day": "#2DD4BF",
        "Night": "#818CF8"
    },
    text="cm_per_order",
    title="Contribution Margin per Order: Day vs Night",
    labels={
        "hour_band": "Hour Band",
        "cm_per_order": "CM per Order (INR)"
    }
)

fig_band_cm.update_traces(
    texttemplate="₹%{y:,.2f}",
    textposition="outside"
)

fig_band_cm.update_layout(
    showlegend=False
)

fig_band_cm.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray"
)

st.plotly_chart(
    fig_band_cm,
    use_container_width=True
)

st.dataframe(
    band_summary.round(2),
    use_container_width=True,
    hide_index=True
)

# ==================================================
# STORE-LEVEL NIGHT ECONOMICS
# ==================================================

st.divider()

st.header("Store-Level Night Economics")

st.caption(
    "Full operating economics for night-enabled stores. "
    "Respects city and week filters. Includes both "
    "experiment groups and all scheduled store-nights."
)

store_calendar = store_night.copy()

store_calendar["week_number"] = (
    (
        store_calendar["order_date"] -
        pd.Timestamp("2026-08-03")
    ).dt.days // 7
) + 1

filtered_store_nights = store_calendar[
    (store_calendar["city"].isin(selected_cities)) &
    (store_calendar["week_number"].between(
        selected_weeks[0],
        selected_weeks[1]
    ))
].copy()

if filtered_store_nights.empty:

    st.info(
        "No scheduled night operations exist "
        "for the selected cities and weeks."
    )

else:

    # ----------------------------------------------
    # STORE NETWORK KPIs
    # ----------------------------------------------

    profitable_nights = (
        filtered_store_nights[
            "contribution_margin"
        ] > 0
    ).sum()

    loss_making_nights = (
        filtered_store_nights[
            "contribution_margin"
        ] < 0
    ).sum()

    profitable_night_rate = (
        profitable_nights /
        len(filtered_store_nights) * 100
    )

    store_col1, store_col2, store_col3, store_col4 = (
        st.columns(4)
    )

    store_col1.metric(
        "Enabled Stores",
        filtered_store_nights["store_id"].nunique()
    )

    store_col2.metric(
        "Scheduled Store Nights",
        f"{len(filtered_store_nights):,}"
    )

    store_col3.metric(
        "Profitable Nights",
        f"{profitable_nights:,}"
    )

    store_col4.metric(
        "Profitable Night Rate",
        f"{profitable_night_rate:.2f}%"
    )

    st.caption(
        f"Loss-making nights: {loss_making_nights:,}"
    )

    # ----------------------------------------------
    # STORE PROFITABILITY RANKING
    # ----------------------------------------------

    store_summary = (
        filtered_store_nights.groupby(
            ["store_id", "city"],
            as_index=False
        )
        .agg(
            store_nights=("order_date", "count"),
            total_orders=("total_orders", "sum"),
            total_fixed_cost=("fixed_night_cost", "sum"),
            total_cm_before_fixed=("cm_before_fixed", "sum"),
            total_cm=("contribution_margin", "sum")
        )
    )

    store_summary["orders_per_night"] = (
        store_summary["total_orders"] /
        store_summary["store_nights"]
    )

    store_summary["cm_per_order"] = (
        store_summary["total_cm"] /
        store_summary["total_orders"].replace(0, np.nan)
    )

    store_summary["profitability"] = np.where(
        store_summary["total_cm"] >= 0,
        "Positive",
        "Negative"
    )

    fig_store_ranking = px.bar(
        store_summary.sort_values("total_cm"),
        x="total_cm",
        y="store_id",
        orientation="h",
        color="profitability",
        color_discrete_map={
            "Positive": "#22C55E",
            "Negative": "#EF4444"
        },
        hover_data=[
            "city",
            "total_orders",
            "orders_per_night",
            "cm_per_order"
        ],
        title="Store Profitability Ranking",
        labels={
            "store_id": "Store",
            "total_cm": "Total Contribution Margin (INR)"
        }
    )

    fig_store_ranking.update_layout(
        height=550,
        showlegend=False
    )

    fig_store_ranking.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray"
    )

    st.plotly_chart(
        fig_store_ranking,
        use_container_width=True
    )

    # ----------------------------------------------
    # STORE BREAK-EVEN ANALYSIS
    # ----------------------------------------------

    store_summary["cm_before_fixed_per_order"] = (
        store_summary["total_cm_before_fixed"] /
        store_summary["total_orders"].replace(0, np.nan)
    )

    store_summary["fixed_cost_per_night"] = (
        store_summary["total_fixed_cost"] /
        store_summary["store_nights"]
    )

    positive_unit_margin = (
        store_summary["cm_before_fixed_per_order"]
        .where(
            store_summary["cm_before_fixed_per_order"] > 0
        )
    )

    store_summary["break_even_orders_per_night"] = (
        store_summary["fixed_cost_per_night"] /
        positive_unit_margin
    )

    store_summary["required_growth_pct"] = (
        (
            store_summary["break_even_orders_per_night"] /
            store_summary["orders_per_night"].replace(
                0, np.nan
            ) - 1
        ) * 100
    ).clip(lower=0)

    st.subheader("Store Break-even Analysis")

    st.dataframe(
        store_summary[
            [
                "store_id",
                "city",
                "total_orders",
                "orders_per_night",
                "cm_per_order",
                "total_cm",
                "break_even_orders_per_night",
                "required_growth_pct"
            ]
        ].sort_values(
            "total_cm",
            ascending=False
        ).round(2),
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Break-even estimates assume unchanged contribution "
        "before fixed costs per order and unchanged "
        "fixed operating costs."
    )

    # ----------------------------------------------
    # INTERACTIVE STORE DRILLDOWN
    # ----------------------------------------------

    st.subheader("Individual Store Drilldown")

    store_options = sorted(
        filtered_store_nights["store_id"].unique()
    )

    selected_store = st.selectbox(
        "Select a Store",
        options=store_options
    )

    selected_store_data = (
        filtered_store_nights[
            filtered_store_nights["store_id"] ==
            selected_store
        ]
        .sort_values("order_date")
    )

    selected_store_city = (
        selected_store_data["city"].iloc[0]
    )

    selected_store_orders = (
        selected_store_data["total_orders"].sum()
    )

    selected_store_cm = (
        selected_store_data["contribution_margin"].sum()
    )

    selected_store_cm_per_order = (
        selected_store_cm / selected_store_orders
        if selected_store_orders > 0
        else np.nan
    )

    st.markdown(
        f"**Store:** {selected_store} | "
        f"**City:** {selected_store_city}"
    )

    sc1, sc2, sc3 = st.columns(3)

    sc1.metric(
        "Store Orders",
        f"{selected_store_orders:,}"
    )

    sc2.metric(
        "Store Contribution Margin",
        format_inr(selected_store_cm)
    )

    sc3.metric(
        "CM per Order",
        (
            format_inr(selected_store_cm_per_order)
            if pd.notna(selected_store_cm_per_order)
            else "N/A"
        )
    )

    # Daily order trends

    fig_store_orders = px.line(
        selected_store_data,
        x="order_date",
        y="total_orders",
        markers=True,
        title="Daily Night Orders",
        labels={
            "order_date": "Date",
            "total_orders": "Orders"
        }
    )

    store_break_even = store_summary.loc[
        store_summary["store_id"] == selected_store,
        "break_even_orders_per_night"
    ].iloc[0]

    if pd.notna(store_break_even):

        fig_store_orders.add_hline(
            y=store_break_even,
            line_dash="dash",
            line_color="#EF4444",
            annotation_text="Break-even target"
        )

    st.plotly_chart(
        fig_store_orders,
        use_container_width=True
    )

    # Daily contribution margin

    selected_store_data = selected_store_data.copy()

    selected_store_data["profitability"] = np.where(
        selected_store_data["contribution_margin"] >= 0,
        "Positive",
        "Negative"
    )

    fig_store_daily_cm = px.bar(
        selected_store_data,
        x="order_date",
        y="contribution_margin",
        color="profitability",
        color_discrete_map={
            "Positive": "#22C55E",
            "Negative": "#EF4444"
        },
        title="Daily Store Contribution Margin",
        labels={
            "order_date": "Date",
            "contribution_margin": "CM (INR)"
        }
    )

    fig_store_daily_cm.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_store_daily_cm,
        use_container_width=True
    )

    with st.expander("View Daily Store Performance"):

        st.dataframe(
            selected_store_data[
                [
                    "order_date",
                    "total_orders",
                    "net_revenue",
                    "variable_cost",
                    "fixed_night_cost",
                    "contribution_margin"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )
# ==================================================
# A/B EXPERIMENT ANALYSIS
# ==================================================

st.divider()

st.header("A/B Experiment Analysis")

st.caption(
    "Full eight-week randomized experiment. "
    "This section intentionally uses all assigned "
    "customers and is independent of sidebar filters."
)

# --------------------------------------------------
# LOAD EXPERIMENT RESULTS
# --------------------------------------------------

@st.cache_data
def load_experiment_results():

    folder = BASE_DIR / "processed/experiment"

    files = [
        "experiment_summary",
        "experiment_statistical_tests",
        "weekly_treatment_lift",
        "weekly_financial_impact",
        "phase_comparison",
        "novelty_test",
        "incremental_impact",
        "randomization_summary",
        "baseline_balance_tests"
    ]

    return {
        name: pd.read_csv(folder / f"{name}.csv")
        for name in files
    }


exp_results = load_experiment_results()

exp_summary = exp_results[
    "experiment_summary"
].set_index("experiment_group")

exp_tests = exp_results[
    "experiment_statistical_tests"
].set_index("metric")

weekly_lift = exp_results["weekly_treatment_lift"]

weekly_financial = exp_results[
    "weekly_financial_impact"
]

phase_results = exp_results["phase_comparison"]

novelty_results = exp_results["novelty_test"].iloc[0]

incremental_results = exp_results[
    "incremental_impact"
].iloc[0]

# --------------------------------------------------
# EXPERIMENT KPI CARDS
# --------------------------------------------------

control = exp_summary.loc["control"]

treatment = exp_summary.loc["free_delivery"]

order_lift = exp_tests.loc[
    "night_orders", "relative_change_pct"
]

cm_change = exp_tests.loc[
    "night_cm_before_fixed", "relative_change_pct"
]

conversion_change = (
    exp_tests.loc["night_conversion", "difference"]
    * 100
)

aov_change = exp_tests.loc[
    "aov", "relative_change_pct"
]

st.subheader("Experiment Results")

e1, e2, e3, e4 = st.columns(4)

e1.metric(
    "Order Frequency Lift",
    f"{order_lift:+.2f}%",
    "Statistically significant"
)

e2.metric(
    "CM Before Fixed / User",
    f"{cm_change:+.2f}%",
    "Statistically significant",
    delta_color="inverse"
)

e3.metric(
    "Conversion Difference",
    f"{conversion_change:+.2f} pp",
    "Not significant",
    delta_color="off"
)

e4.metric(
    "AOV Lift",
    f"{aov_change:+.2f}%",
    "Not significant",
    delta_color="off"
)

st.caption(
    f"Control: {int(control['assigned_users']):,} users | "
    f"Free delivery: "
    f"{int(treatment['assigned_users']):,} users"
)

# --------------------------------------------------
# CONTROL VS TREATMENT CHARTS
# --------------------------------------------------

group_colors = {
    "Control": "#2DD4BF",
    "Free Delivery": "#818CF8"
}

comparison_metrics = [
    (
        "orders_per_assigned_user",
        "Orders per Assigned User"
    ),
    (
        "conversion_rate_pct",
        "Customer Conversion (%)"
    ),
    (
        "aov",
        "Average Order Value (INR)"
    ),
    (
        "cm_before_fixed_per_user",
        "CM Before Fixed Costs per User (INR)"
    )
]

exp_chart_columns = st.columns(2)

for i, (metric, chart_title) in enumerate(
    comparison_metrics
):

    comparison_df = pd.DataFrame({
        "Group": ["Control", "Free Delivery"],
        "Value": [
            control[metric],
            treatment[metric]
        ]
    })

    fig = px.bar(
        comparison_df,
        x="Group",
        y="Value",
        color="Group",
        color_discrete_map=group_colors,
        text="Value",
        title=chart_title
    )

    fig.update_traces(
        texttemplate="%{y:,.3f}",
        textposition="outside"
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title=None,
        yaxis_title=None,
        height=350
    )

    exp_chart_columns[i % 2].plotly_chart(
        fig,
        use_container_width=True
    )

# --------------------------------------------------
# STATISTICAL SIGNIFICANCE TABLE
# --------------------------------------------------

st.subheader("Statistical Significance")

test_display = exp_tests.reset_index().copy()

metric_names = {
    "night_conversion": "Customer Conversion (pp)",
    "night_orders": "Orders per Assigned User",
    "night_gmv": "GMV per Assigned User (INR)",
    "night_cm_before_fixed":
        "CM Before Fixed per User (INR)",
    "night_cm": "Allocated CM per User (INR)",
    "night_refund_adjusted_cm":
        "Refund-adjusted CM per User (INR)",
    "aov": "Average Order Value (INR)"
}

# Convert conversion proportions into percentages
# and percentage-point differences.

conversion_mask = (
    test_display["metric"] == "night_conversion"
)

conversion_columns = [
    "control_mean",
    "treatment_mean",
    "difference",
    "ci_lower",
    "ci_upper"
]

test_display.loc[
    conversion_mask,
    conversion_columns
] = test_display.loc[
    conversion_mask,
    conversion_columns
] * 100

test_display["metric"] = (
    test_display["metric"].map(metric_names)
)

test_display["result"] = np.where(
    test_display["significant"],
    "Significant",
    "Not significant"
)

test_display["p_value"] = (
    test_display["p_value"]
    .map(lambda x: f"{x:.3e}")
)

test_display = test_display[
    [
        "metric",
        "control_mean",
        "treatment_mean",
        "difference",
        "ci_lower",
        "ci_upper",
        "p_value",
        "result"
    ]
]

test_display.columns = [
    "Metric",
    "Control",
    "Treatment",
    "Difference",
    "95% CI Lower",
    "95% CI Upper",
    "P-value",
    "Result"
]

st.dataframe(
    test_display.round(4),
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Customer-level statistical inference with "
    "two-sided tests, 95% confidence intervals "
    "and significance level 0.05. "
    "Individual tests are not adjusted for "
    "multiple comparisons."
)

# ==================================================
# NOVELTY EFFECT ANALYSIS
# ==================================================

st.divider()

st.subheader("Novelty Effect and Treatment Decay")

fig_novelty = px.line(
    weekly_lift,
    x="experiment_week",
    y="lift_pct",
    markers=True,
    title="Weekly Free Delivery Order Frequency Lift",
    labels={
        "experiment_week": "Experiment Week",
        "lift_pct": "Treatment Lift (%)"
    }
)

fig_novelty.update_traces(
    line=dict(color="#818CF8", width=3),
    marker=dict(size=9)
)

fig_novelty.update_xaxes(dtick=1)

fig_novelty.add_hline(
    y=0,
    line_dash="dash",
    line_color="gray"
)

fig_novelty.add_vline(
    x=4.5,
    line_dash="dot",
    line_color="#FBBF24",
    annotation_text="Early / Late"
)

st.plotly_chart(
    fig_novelty,
    use_container_width=True
)

# --------------------------------------------------
# EARLY VS LATE TREATMENT EFFECT
# --------------------------------------------------

early_lift = phase_results.loc[
    phase_results["experiment_phase"] == "Early",
    "lift_pct"
].iloc[0]

late_lift = phase_results.loc[
    phase_results["experiment_phase"] == "Late",
    "lift_pct"
].iloc[0]

lift_reduction = (
    (early_lift - late_lift) /
    early_lift * 100
)

n1, n2, n3 = st.columns(3)

n1.metric(
    "First Four Weeks Lift",
    f"{early_lift:.2f}%"
)

n2.metric(
    "Last Four Weeks Lift",
    f"{late_lift:.2f}%"
)

n3.metric(
    "Reduction in Treatment Lift",
    f"{lift_reduction:.2f}%"
)

st.info(
    f"Treatment effect decay: "
    f"{novelty_results['difference']:.4f} orders/user. "
    f"P-value: {novelty_results['p_value']:.3e}. "
    f"95% CI: "
    f"[{novelty_results['ci_lower']:.4f}, "
    f"{novelty_results['ci_upper']:.4f}]."
)

st.caption(
    "The treatment effect declined significantly "
    "over time, consistent with novelty decay. "
    "The analysis does not establish novelty as "
    "the sole underlying cause."
)

# --------------------------------------------------
# WEEKLY FINANCIAL IMPACT
# --------------------------------------------------

fig_weekly_financial = px.line(
    weekly_financial,
    x="experiment_week",
    y=["control", "free_delivery"],
    markers=True,
    title="Weekly CM Before Fixed Costs per User",
    labels={
        "experiment_week": "Experiment Week",
        "value": "Contribution Margin (INR)",
        "variable": "Experiment Group"
    },
    color_discrete_sequence=[
        "#2DD4BF",
        "#818CF8"
    ]
)

fig_weekly_financial.update_xaxes(dtick=1)

st.plotly_chart(
    fig_weekly_financial,
    use_container_width=True
)

# ==================================================
# INCREMENTAL FINANCIAL IMPACT
# ==================================================

st.divider()

st.subheader("Incremental Financial Impact")

i1, i2, i3 = st.columns(3)

i1.metric(
    "Estimated Incremental Orders",
    f"{incremental_results['estimated_incremental_orders']:,.0f}"
)

i2.metric(
    "Incremental CM Impact",
    format_inr(
        incremental_results["estimated_incremental_cm"]
    )
)

i3.metric(
    "CM Lost per Additional Order",
    format_inr(
        incremental_results[
            "cm_cost_per_incremental_order"
        ]
    )
)

st.caption(
    "Incremental estimates use control-group "
    "per-user performance as the counterfactual. "
    "Financial impact excludes shared fixed store "
    "costs. CM lost per additional order is an "
    "experiment-level estimate, not a direct "
    "individual order cost."
)

# --------------------------------------------------
# RANDOMIZATION VALIDATION
# --------------------------------------------------

with st.expander("Experiment Randomization and Balance"):

    st.markdown("**Randomization Checks**")

    st.dataframe(
        exp_results["randomization_summary"],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Baseline Balance Tests**")

    st.dataframe(
        exp_results["baseline_balance_tests"],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "No significant sample ratio mismatch "
        "or city imbalance was detected. "
        "Small baseline differences exist, but "
        "observed standardized mean differences "
        "were below 0.10."
    )

# --------------------------------------------------
# EXPERIMENT RECOMMENDATION
# --------------------------------------------------

st.error(
    "Recommendation: Do not expand blanket free "
    "delivery under the current cost structure."
)

st.markdown("""
**Recommended alternatives to test:**

- Minimum basket value for free delivery.
- Limited first-order incentives.
- Targeted customer promotions.
- City-specific delivery pricing.

Future experiments should prioritize incremental
contribution margin per assigned customer alongside
order frequency and conversion.
""")
# ==================================================
# DATA QUALITY AND RELIABILITY
# ==================================================

st.divider()

st.header("Data Quality & Reliability")

st.caption(
    "Full-dataset cleaning and reconciliation results. "
    "These audit metrics are independent of sidebar filters."
)

# --------------------------------------------------
# LOAD DATA QUALITY RESULTS
# --------------------------------------------------

@st.cache_data
def load_quality_results():

    audit = pd.read_csv(
        BASE_DIR / "processed/data_quality_audit.csv"
    )

    reconciliation = pd.read_csv(
        BASE_DIR / "processed/row_reconciliation.csv"
    )

    return audit, reconciliation


quality_audit, row_reconciliation = (
    load_quality_results()
)

# --------------------------------------------------
# DATA QUALITY KPI CARDS
# --------------------------------------------------

dq1, dq2, dq3, dq4 = st.columns(4)

dq1.metric(
    "Raw Transaction Rows",
    "340,249"
)

dq2.metric(
    "Duplicates Removed",
    "3,702"
)

dq3.metric(
    "Test Orders Removed",
    "900"
)

dq4.metric(
    "Cleaned Delivered Orders",
    f"{len(orders):,}"
)

# --------------------------------------------------
# DATA CLEANING WATERFALL
# --------------------------------------------------

fig_cleaning = go.Figure(
    go.Waterfall(
        orientation="v",

        measure=[
            "absolute",
            "relative",
            "relative",
            "relative",
            "relative",
            "total"
        ],

        x=[
            "Raw Rows",
            "Duplicates",
            "Test Orders",
            "Cancelled",
            "Refund Transactions",
            "Delivered Orders"
        ],

        y=[
            340249,
            -3702,
            -900,
            -8661,
            -10005,
            0
        ],

        text=[
            "340,249",
            "-3,702",
            "-900",
            "-8,661",
            "-10,005",
            "316,981"
        ],

        textposition="outside",

        decreasing={
            "marker": {"color": "#F59E0B"}
        },

        increasing={
            "marker": {"color": "#818CF8"}
        },

        totals={
            "marker": {"color": "#2DD4BF"}
        },

        connector={
            "line": {"color": "#94A3B8"}
        }
    )
)

fig_cleaning.update_layout(
    title="Raw Transactions to Cleaned Delivered Orders",
    yaxis_title="Number of Rows",
    showlegend=False,
    height=450
)

st.plotly_chart(
    fig_cleaning,
    use_container_width=True
)

st.caption(
    "Cancelled orders and refund transactions are "
    "excluded from delivered-order counts, not classified "
    "as data errors. Refund values are reconciled "
    "against their original delivered orders."
)

# --------------------------------------------------
# DATA QUALITY AUDIT TABLE
# --------------------------------------------------

st.subheader("Data Quality Audit")

st.dataframe(
    quality_audit,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Issue counts can overlap because the same raw "
    "transaction may contain multiple quality issues. "
    "Counts also reflect different cleaning stages."
)

with st.expander("View Row Reconciliation"):

    st.dataframe(
        row_reconciliation,
        use_container_width=True,
        hide_index=True
    )

# --------------------------------------------------
# VALIDATION CHECKS
# --------------------------------------------------

st.subheader("Data Validation Checks")

quality_checks = {
    "Delivered order count reconciled":
        len(orders) == 316981,

    "No duplicate delivered order IDs":
        orders["order_id"].is_unique,

    "No missing normalized timestamps":
        orders["created_at_ist"].isna().sum() == 0,

    "Four standardized cities":
        orders["city"].nunique() == 4,

    "No missing experiment assignments":
        orders["experiment_group"].isna().sum() == 0,

    "No negative net GMV":
        (orders["net_gmv"] >= 0).all(),

    "All scheduled store-nights included":
        len(store_night) == 896,

    "Fixed store cost reconciled":
        np.isclose(
            store_night["fixed_night_cost"].sum(),
            2060800
        ),

    "Refund values reconciled":
        np.isclose(
            orders["gmv"].sum()
            - orders["refund_amount"].sum(),
            orders["net_gmv"].sum()
        ),

    "Contribution margin reconciled":
        np.isclose(
            orders["cm_before_fixed"].sum()
            - store_night["fixed_night_cost"].sum(),
            orders["contribution_margin"].sum()
        )
}

validation_df = pd.DataFrame({
    "Validation Check": list(quality_checks.keys()),

    "Status": [
        "PASS" if result else "FAIL"
        for result in quality_checks.values()
    ]
})

st.dataframe(
    validation_df,
    use_container_width=True,
    hide_index=True
)

passed_checks = sum(quality_checks.values())

if all(quality_checks.values()):

    st.success(
        f"All {passed_checks} dashboard data "
        "validation checks passed."
    )

else:

    st.error(
        f"{passed_checks} of {len(quality_checks)} "
        "validation checks passed. Review failures."
    )

# ==================================================
# DOWNLOADABLE RESULTS
# ==================================================

st.divider()

st.header("Download Analysis Data")

st.caption(
    "Export aggregated dashboard results "
    "for further analysis and reporting."
)

# Filtered city summary

city_csv = city_display.to_csv(
    index=False
).encode("utf-8")

# Weekly performance summary

weekly_csv = weekly_data.to_csv(
    index=False
).encode("utf-8")

# Data quality audit

audit_csv = quality_audit.to_csv(
    index=False
).encode("utf-8")

# Statistical test results

experiment_csv = exp_tests.reset_index().to_csv(
    index=False
).encode("utf-8")

d1, d2 = st.columns(2)

d1.download_button(
    label="Download City Performance",
    data=city_csv,
    file_name="city_performance.csv",
    mime="text/csv"
)

d2.download_button(
    label="Download Weekly Performance",
    data=weekly_csv,
    file_name="weekly_performance.csv",
    mime="text/csv"
)

d3, d4 = st.columns(2)

d3.download_button(
    label="Download Data Quality Audit",
    data=audit_csv,
    file_name="data_quality_audit.csv",
    mime="text/csv"
)

d4.download_button(
    label="Download Experiment Results",
    data=experiment_csv,
    file_name="experiment_results.csv",
    mime="text/csv"
)

# ==================================================
# 12. METHODOLOGY
# ==================================================

with st.expander("KPI Definitions and Methodology"):

    st.markdown("""
    **Delivered Orders:** Number of cleaned delivered orders.

    **Gross GMV:** Total merchandise value before refunds.

    **Average Order Value:** Gross GMV divided by delivered orders.

    **Contribution Margin:** Net revenue minus rider costs,
    packaging costs and allocated night-store fixed costs.

    **Repeat Customer Rate:** Percentage of purchasing customers
    who placed at least two orders within the selected filters.

    **On-time Delivery Rate:** Percentage of orders delivered
    within their promised delivery time.

    **Net GMV:** Gross GMV minus refunds.

    **Experiment Group:** Customer assignment to control or
    free delivery. Treatment started on 28 September 2026.
    Pre-launch group labels represent future assignment only.

    **Fixed Cost Allocation:** Night-store fixed costs are
    allocated across orders within each store-night.
    Experiment-group margins represent allocated profitability,
    not independent operating costs.

    **Refund Treatment:** The primary contribution margin
    follows the supplied cost-sheet formula. Refund-adjusted
    contribution margin is evaluated separately.
    """)

# ==================================================
# 13. DASHBOARD FOOTER
# ==================================================

st.divider()

st.caption(
    "Zippto Night Owl Analytics | "
    "Business Analytics Case Study | "
    "16 Weeks of Operational Data"
)

# =====================================================
# BONUS 3 — ASK THE DATA
# =====================================================

from ask_data import ask_question, SAMPLE_QUESTIONS


st.divider()

st.header("Ask the Data")

st.markdown(
    """
    Explore Zippto's business performance using natural-language
    questions. Get data-grounded answers, supporting evidence,
    calculation logic and business interpretations.
    """
)

st.caption(
    "Answers use validated analytical datasets and are independent "
    "of the dashboard sidebar filters."
)

col1, col2 = st.columns(2)

with col1:

    st.markdown("**Supported analysis**")

    st.markdown(
        """
        - Demand and order volume
        - Revenue and average order value
        - City-level profitability
        - Delivery performance
        - Customer retention and refunds
        - Data quality
        """
    )

with col2:

    st.markdown("**Advanced analysis**")

    st.markdown(
        """
        - Break-even requirements
        - Free delivery experiment
        - Novelty effect
        - Daytime spillover
        - Four-week demand forecast
        - Business recommendations
        """
    )


selected_question = st.selectbox(
    "Choose an example question",
    ["Type your own question"] + SAMPLE_QUESTIONS,
    key="ask_data_example"
)


if selected_question != "Type your own question":

    question = selected_question

    st.info(question)

else:

    question = st.text_input(
        "Enter your business question",
        placeholder="Which city has the worst night profitability?",
        key="ask_data_custom_question"
    )


if st.button(
    "Analyze Question",
    type="primary",
    key="ask_data_submit"
):

    with st.spinner("Analyzing verified business data..."):

        result = ask_question(question)

    st.session_state["ask_data_result"] = result

    st.session_state["ask_data_question"] = question


if "ask_data_result" in st.session_state:

    result = st.session_state["ask_data_result"]

    st.subheader("Analysis Result")

    st.markdown(
        f"**Question:** "
        f"{st.session_state['ask_data_question']}"
    )

    if result["status"] == "success":

        st.success("Analysis completed successfully.")

        st.markdown("#### Answer")

        st.markdown(result["answer"])

        if result.get("interpretation"):

            st.markdown("#### Business Interpretation")

            st.info(result["interpretation"])

        if result.get("table") is not None:

            st.markdown("#### Supporting Evidence")

            evidence = result["table"]

            st.dataframe(
                evidence,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                label="Download Supporting Evidence",
                data=evidence.to_csv(index=False).encode("utf-8"),
                file_name="ask_data_evidence.csv",
                mime="text/csv",
                key="ask_data_download"
            )

        with st.expander("Calculation Logic and Data Sources"):

            st.markdown("**Calculation methodology**")

            st.write(result.get("calculation"))

            st.markdown("**Source datasets**")

            st.code(result.get("source"), language="text")

            st.markdown("**Detected question parameters**")

            parsed = result.get("parsed_question", {})

            st.json(
                {
                    "intent": parsed.get("intent"),
                    "city": parsed.get("city"),
                    "hour_band": parsed.get("hour_band"),
                    "ranking": parsed.get("ranking")
                }
            )

    elif result["status"] == "unsupported":

        st.warning(result["answer"])

        st.markdown(
            "Try selecting one of the supported example questions."
        )

    else:

        st.error(result["answer"])


with st.expander("About the Ask the Data engine"):

    st.markdown(
        """
        **Architecture**

        This feature uses a deterministic, rule-based
        natural-language question engine.

        Questions are normalized and classified by intent,
        city, hour band and ranking preference. The engine
        retrieves validated analytical datasets and calculates
        answers using predefined business metric definitions.

        **Validation**

        - 27 dataset loading checks
        - 14 question interpretation examples
        - 35 direct answer-generation tests
        - 26 supported end-to-end routing tests
        - 11 unsupported question tests

        **Advantages**

        - Reproducible numerical answers
        - Traceable source datasets
        - Transparent calculation logic
        - No external LLM API dependency
        - No additional API costs

        **Limitations**

        - Supports predefined analytical intents.
        - Does not support unrestricted conversation.
        - Arbitrary date ranges and multi-city comparisons
          are not supported.
        - Some questions return category-level summaries.
        - Answers are based on the historical dataset,
          not live operational data.
        """
    )