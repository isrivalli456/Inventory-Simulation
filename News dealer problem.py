import random

import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Newspaper Dealer Simulation",
    page_icon="🗞️",
    layout="wide"
)

st.title("🗞️ Newspaper Dealer Profit Simulation")

MAX_DAYS = 100

# =========================================================
# DISTRIBUTION DATA
# =========================================================

# Type of newsday
newsday_types = ["Good", "Fair", "Poor"]

newsday_probabilities = [0.35, 0.45, 0.20]

# Daily demand of papers
demand_values = [40, 50, 60, 70, 80, 90, 100]

demand_probabilities = {
    "Good": [0.03, 0.05, 0.15, 0.20, 0.35, 0.15, 0.07],
    "Fair": [0.10, 0.18, 0.40, 0.20, 0.08, 0.04, 0.00],
    "Poor": [0.44, 0.22, 0.16, 0.12, 0.06, 0.00, 0.00]
}

# Random digits given in the problem (first 20 days)
given_newsday_random_digits = [
    94, 77, 49, 45, 43, 32, 49, 0, 16, 24,
    31, 14, 41, 61, 85, 8, 15, 97, 52, 78
]

given_demand_random_digits = [
    80, 20, 15, 88, 98, 65, 86, 73, 24, 60,
    60, 29, 18, 90, 93, 73, 21, 45, 76, 96
]

# =========================================================
# FUNCTIONS FOR CUMULATIVE PROBABILITY AND RANGES
# =========================================================

def build_ranges(probabilities):
    """
    Returns the cumulative probabilities and the random digit
    ranges (low, high) for a list of probabilities.
    A probability of 0 has no random digit range (None).
    """

    cumulative = []
    ranges = []

    running_total = 0

    for probability in probabilities:

        low = running_total + 1

        running_total += round(probability * 100)

        cumulative.append(running_total / 100)

        if probability == 0:
            ranges.append(None)
        else:
            ranges.append((low, running_total))

    return cumulative, ranges


def range_text(random_range):

    if random_range is None:
        return "-"

    low, high = random_range

    # 100 is written as 00 in random digit tables
    if high == 100:
        return f"{low:02d}-00"

    return f"{low:02d}-{high:02d}"


def find_value(random_digit, values, ranges):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    for value, random_range in zip(values, ranges):

        if random_range is None:
            continue

        low, high = random_range

        if low <= random_digit <= high:
            return value

    return None


def editor_height(rows):

    # Show up to about 10 rows and scroll for the remaining rows
    return min(400, 38 + 35 * rows)


# Cumulative probabilities and ranges
newsday_cumulative, newsday_ranges = build_ranges(
    newsday_probabilities
)

demand_cumulative = {}
demand_ranges = {}

for newsday in newsday_types:

    cumulative, ranges = build_ranges(
        demand_probabilities[newsday]
    )

    demand_cumulative[newsday] = cumulative
    demand_ranges[newsday] = ranges

# =========================================================
# SIMULATION INPUTS
# =========================================================

st.subheader("⚙️ Simulation Inputs")

col_a, col_b = st.columns(2)

with col_a:
    number_of_days = st.number_input(
        "Number of Days (iterations, maximum 100)",
        min_value=1,
        max_value=MAX_DAYS,
        value=MAX_DAYS,
        step=1
    )

with col_b:
    random_seed = st.number_input(
        "Seed for generated random digits (days 21 to 100)",
        min_value=0,
        value=1,
        step=1
    )

number_of_days = int(number_of_days)

random_seed = int(random_seed)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    papers_purchased = st.number_input(
        "Papers Purchased Daily (bundles of 10)",
        min_value=10,
        value=70,
        step=10
    )

with col2:
    cost_per_paper = st.number_input(
        "Cost per Paper (₹)",
        min_value=0.0,
        value=0.33,
        step=0.01,
        format="%.2f"
    )

with col3:
    selling_price = st.number_input(
        "Selling Price per Paper (₹)",
        min_value=0.0,
        value=0.50,
        step=0.01,
        format="%.2f"
    )

with col4:
    scrap_price = st.number_input(
        "Scrap Value per Paper (₹)",
        min_value=0.0,
        value=0.05,
        step=0.01,
        format="%.2f"
    )

with col5:
    lost_profit_per_paper = st.number_input(
        "Lost Profit per Paper Not Provided (₹)",
        min_value=0.0,
        value=0.17,
        step=0.01,
        format="%.2f"
    )

# Newspapers can be purchased only in bundles of 10
if papers_purchased % 10 != 0:

    st.error(
        "❌ Newspapers can be purchased only in bundles of 10. "
        "Please enter a multiple of 10."
    )

    st.stop()

# Fixed daily cost
daily_cost = round(papers_purchased * cost_per_paper, 2)

st.write(
    f"Simulation of the daily profit of a news dealer for "
    f"{number_of_days} days using the Monte Carlo method."
)

# =========================================================
# TABLE 1 - TYPE OF NEWSDAY
# =========================================================

st.subheader("📊 Table 1 - Type of Newsday")

newsday_df = pd.DataFrame({
    "Type of Newsday": newsday_types,
    "Probability": newsday_probabilities,
    "Cumulative Probability": newsday_cumulative,
    "Random Digit Range": [
        range_text(r) for r in newsday_ranges
    ]
})

st.dataframe(
    newsday_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - DEMAND DISTRIBUTION
# =========================================================

st.subheader("📊 Table 2 - Distribution of Papers Demanded")

demand_df = pd.DataFrame({
    "Demand": demand_values,

    "Good Prob": demand_probabilities["Good"],
    "Fair Prob": demand_probabilities["Fair"],
    "Poor Prob": demand_probabilities["Poor"],

    "Good Cum Prob": demand_cumulative["Good"],
    "Fair Cum Prob": demand_cumulative["Fair"],
    "Poor Cum Prob": demand_cumulative["Poor"],

    "Good RD": [range_text(r) for r in demand_ranges["Good"]],
    "Fair RD": [range_text(r) for r in demand_ranges["Fair"]],
    "Poor RD": [range_text(r) for r in demand_ranges["Poor"]]
})

st.dataframe(
    demand_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# DEFAULT RANDOM DIGITS
# =========================================================

# The first 20 digits are the ones given in the problem.
# The remaining digits (up to 100 days) are generated with the
# seed, so the same seed always gives the same digits.

generator = random.Random(random_seed)

extra_newsday_digits = [
    generator.randint(0, 99)
    for _ in range(MAX_DAYS - len(given_newsday_random_digits))
]

extra_demand_digits = [
    generator.randint(0, 99)
    for _ in range(MAX_DAYS - len(given_demand_random_digits))
]

all_newsday_random_digits = (
    given_newsday_random_digits + extra_newsday_digits
)

all_demand_random_digits = (
    given_demand_random_digits + extra_demand_digits
)

default_newsday_random_digits = (
    all_newsday_random_digits[:number_of_days]
)

default_demand_random_digits = (
    all_demand_random_digits[:number_of_days]
)

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit in the table below and the whole "
    "simulation updates automatically. Digits can be from 0 to 100 "
    "(0 is treated as 00 = 100). The first 20 days use the digits given "
    "in the problem; the remaining days use digits generated from the "
    "seed above."
)

random_digit_df = pd.DataFrame({
    "Day": range(1, number_of_days + 1),
    "RD for Type of Newsday": default_newsday_random_digits,
    "RD for Demand": default_demand_random_digits
})

edited_df = st.data_editor(
    random_digit_df,
    width="stretch",
    height=editor_height(len(random_digit_df)),
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Day": st.column_config.NumberColumn(
            "Day",
            disabled=True
        ),
        "RD for Type of Newsday": st.column_config.NumberColumn(
            "RD for Type of Newsday",
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
            step=1
        ),
        "RD for Demand": st.column_config.NumberColumn(
            "RD for Demand",
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
            step=1
        )
    },
    key=f"random_digit_editor_{number_of_days}_{random_seed}"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

rd_columns = [
    "RD for Type of Newsday",
    "RD for Demand"
]

if edited_df[rd_columns].isna().any().any():
    st.error("❌ Please enter a random digit in every cell.")
    st.stop()

for column in rd_columns:

    if any(
        int(value) < 0 or int(value) > 100
        for value in edited_df[column]
    ):

        st.error(
            f"❌ {column} must be between 0 and 100. "
            "Please correct the value."
        )

        st.stop()

# =========================================================
# SIMULATION
# =========================================================

simulation_results = []

for index, row in edited_df.iterrows():

    day = int(row["Day"])

    newsday_rd = int(row["RD for Type of Newsday"])

    demand_rd = int(row["RD for Demand"])

    # -----------------------------------------------------
    # TYPE OF NEWSDAY
    # -----------------------------------------------------

    newsday = find_value(
        newsday_rd,
        newsday_types,
        newsday_ranges
    )

    # -----------------------------------------------------
    # DEMAND (depends on the type of newsday)
    # -----------------------------------------------------

    demand = find_value(
        demand_rd,
        demand_values,
        demand_ranges[newsday]
    )

    # -----------------------------------------------------
    # PAPERS SOLD, EXCESS DEMAND AND UNSOLD PAPERS
    # -----------------------------------------------------

    papers_sold = min(demand, papers_purchased)

    excess_demand = max(0, demand - papers_purchased)

    unsold_papers = max(0, papers_purchased - demand)

    # -----------------------------------------------------
    # REVENUE, SALVAGE, LOST PROFIT
    # -----------------------------------------------------

    revenue_from_sales = round(
        papers_sold * selling_price, 2
    )

    salvage_from_scrap = round(
        unsold_papers * scrap_price, 2
    )

    loss_of_profit = round(
        excess_demand * lost_profit_per_paper, 2
    )

    # -----------------------------------------------------
    # DAILY PROFIT
    # -----------------------------------------------------

    profit = round(
        revenue_from_sales
        + salvage_from_scrap
        - daily_cost
        - loss_of_profit,
        2
    )

    simulation_results.append({
        "Day": day,
        "RD for Type of Newsday": f"{newsday_rd % 100:02d}",
        "Type of Newsday": newsday,
        "RD for Demand": f"{demand_rd % 100:02d}",
        "Demand": demand,
        "Revenue from Sales": revenue_from_sales,
        "Salvage from Scrap": salvage_from_scrap,
        "Loss of Profit": loss_of_profit,
        "Profit": profit
    })

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.write(
    f"Fixed daily cost = {papers_purchased} × {cost_per_paper:.2f} "
    f"= ₹{daily_cost:.2f}"
)

st.write(
    "Profit = Revenue from Sales + Salvage from Scrap "
    "− Cost − Loss of Profit"
)

st.dataframe(
    simulation_df,
    width="stretch",
    height=min(600, 38 + 35 * len(simulation_df)),
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

total_profit = round(simulation_df["Profit"].sum(), 2)

average_profit = total_profit / number_of_days

total_demand = simulation_df["Demand"].sum()

average_demand = total_demand / number_of_days

maximum_profit = simulation_df["Profit"].max()

minimum_profit = simulation_df["Profit"].min()

days_with_excess_demand = int(
    (simulation_df["Loss of Profit"] > 0).sum()
)

days_with_scrap = int(
    (simulation_df["Salvage from Scrap"] > 0).sum()
)

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Profit",
        f"₹{total_profit:.2f}"
    )

with col2:
    st.metric(
        "Average Profit per Day",
        f"₹{average_profit:.2f}"
    )

with col3:
    st.metric(
        "Total Demand",
        total_demand
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Average Demand per Day",
        f"{average_demand:.2f} papers"
    )

with col5:
    st.metric(
        "Days with Excess Demand",
        days_with_excess_demand
    )

with col6:
    st.metric(
        "Days with Unsold Papers",
        days_with_scrap
    )

col7, col8 = st.columns(2)

with col7:
    st.metric(
        "Maximum Daily Profit",
        f"₹{maximum_profit:.2f}"
    )

with col8:
    st.metric(
        "Minimum Daily Profit",
        f"₹{minimum_profit:.2f}"
    )

# =========================================================
# CHART SETTINGS (readable for up to 100 days)
# =========================================================

# Fewer tick marks and no bar labels when there are many days
tick_step = 1 if number_of_days <= 30 else 5

show_bar_labels = number_of_days <= 30

# =========================================================
# GRAPH 1 - DAILY PROFIT
# =========================================================

st.subheader("💰 Daily Profit")

fig1 = px.bar(
    simulation_df,
    x="Day",
    y="Profit",
    text="Profit" if show_bar_labels else None,
    color="Type of Newsday",
    title="Profit for Each Day"
)

if show_bar_labels:
    fig1.update_traces(
        textposition="outside"
    )

fig1.update_layout(
    xaxis_title="Day",
    yaxis_title="Profit (₹)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - DEMAND VS PAPERS PURCHASED
# =========================================================

st.subheader("📦 Demand vs Papers Purchased")

comparison_df = pd.DataFrame({
    "Day": simulation_df["Day"],
    "Demand": simulation_df["Demand"],
    "Papers Purchased": [papers_purchased] * number_of_days
})

fig2 = px.line(
    comparison_df,
    x="Day",
    y=["Demand", "Papers Purchased"],
    markers=show_bar_labels,
    title="Daily Demand vs Papers Purchased"
)

fig2.update_layout(
    xaxis_title="Day",
    yaxis_title="Number of Papers",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# GRAPH 3 - TYPES OF NEWSDAY
# =========================================================

st.subheader("🗓️ Types of Newsdays")

newsday_counts = (
    simulation_df["Type of Newsday"]
    .value_counts()
    .reindex(newsday_types, fill_value=0)
    .reset_index()
)

newsday_counts.columns = ["Type of Newsday", "Number of Days"]

fig3 = px.bar(
    newsday_counts,
    x="Type of Newsday",
    y="Number of Days",
    text="Number of Days",
    title="Number of Days of Each Newsday Type"
)

fig3.update_traces(
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Type of Newsday",
    yaxis_title="Number of Days"
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# =========================================================
# GRAPH 4 - CUMULATIVE PROFIT
# =========================================================

st.subheader("📈 Cumulative Profit")

cumulative_df = pd.DataFrame({
    "Day": simulation_df["Day"],
    "Cumulative Profit": simulation_df["Profit"].cumsum().round(2)
})

fig4 = px.line(
    cumulative_df,
    x="Day",
    y="Cumulative Profit",
    markers=show_bar_labels,
    title=f"Cumulative Profit Over {number_of_days} Days"
)

fig4.update_layout(
    xaxis_title="Day",
    yaxis_title="Cumulative Profit (₹)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig4,
    width="stretch"
)

# =========================================================
# FINAL RESULTS
# =========================================================

st.subheader("✅ Final Results")

st.write(
    f"**Papers Purchased Daily = {papers_purchased} "
    f"({papers_purchased // 10} bundles)**"
)

st.write(
    f"**Fixed Daily Cost = ₹{daily_cost:.2f}**"
)

st.write(
    f"**Total Demand for {number_of_days} days = {total_demand} papers**"
)

st.write(
    f"**Total Profit for {number_of_days} days = ₹{total_profit:.2f}**"
)

st.write(
    f"**Average Profit per Day = "
    f"₹{total_profit:.2f} / {number_of_days} = "
    f"₹{average_profit:.2f}**"
)

# =========================================================
# FINAL ANSWER BOX
# =========================================================

st.success(
    f"Total Profit = ₹{total_profit:.2f} | "
    f"Average Profit per Day = ₹{average_profit:.2f}"
)
