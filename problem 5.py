import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Newsprint Lead Time Demand Simulation",
    page_icon="📰",
    layout="wide"
)

st.title("📰 Newsprint Lead Time Demand Simulation")

st.write(
    "Simulation of the lead time demand of newsprint for 20 order cycles "
    "using the Monte Carlo method."
)

# =========================================================
# TABLE 1 - DAILY DEMAND DISTRIBUTION
# =========================================================

st.subheader("📊 Table 1 - Daily Demand Distribution")

demand_distribution = pd.DataFrame({
    "Demand": [3, 4, 5, 6],
    "Probability": [0.20, 0.35, 0.30, 0.15],
    "Cumulative Probability": [0.20, 0.55, 0.85, 1.00],
    "Random Digit Range": [
        "01-20",
        "21-55",
        "56-85",
        "86-00"
    ]
})

st.dataframe(
    demand_distribution,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - LEAD TIME DISTRIBUTION
# =========================================================

st.subheader("📊 Table 2 - Lead Time Distribution")

lead_time_distribution = pd.DataFrame({
    "Lead Time (days)": [1, 2, 3],
    "Probability": [0.36, 0.42, 0.22],
    "Cumulative Probability": [0.36, 0.78, 1.00],
    "Random Digit Range": [
        "01-36",
        "37-78",
        "79-00"
    ]
})

st.dataframe(
    lead_time_distribution,
    width="stretch",
    hide_index=True
)

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit from 0 to 100 "
    "(0 is treated as 00 = 100). "
    "All calculations will automatically update."
)

default_lead_time_rd = [
    40, 5, 45, 81, 82, 21, 22, 48, 50, 90,
    18, 20, 95, 30, 31, 75, 77, 84, 88, 60
]

default_demand_day1_rd = [
    1, 50, 7, 40, 25, 18, 90, 80, 82, 51,
    33, 62, 39, 89, 19, 81, 52, 29, 54, 84
]

default_demand_day2_rd = [
    56, 40, 60, 72, 62, 8, 80, 90, 16, 19,
    30, 59, 42, 70, 20, 19, 93, 66, 18, 99
]

default_demand_day3_rd = [
    0, 30, 20, 25, 68, 10, 70, 22, 15, 84,
    31, 55, 40, 80, 21, 20, 0, 68, 95, 0
]

random_digit_df = pd.DataFrame({
    "Cycle": range(1, 21),
    "Lead Time RD": default_lead_time_rd,
    "Demand RD Day 1": default_demand_day1_rd,
    "Demand RD Day 2": default_demand_day2_rd,
    "Demand RD Day 3": default_demand_day3_rd
})

rd_column = st.column_config.NumberColumn(
    min_value=0,      # 0 is allowed (00 = 100)
    max_value=100,
    step=1
)

edited_df = st.data_editor(
    random_digit_df,
    width="stretch",
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Cycle": st.column_config.NumberColumn(
            "Cycle",
            disabled=True
        ),
        "Lead Time RD": st.column_config.NumberColumn(
            "Lead Time RD",
            min_value=0,
            max_value=100,
            step=1
        ),
        "Demand RD Day 1": st.column_config.NumberColumn(
            "Demand RD Day 1",
            min_value=0,
            max_value=100,
            step=1
        ),
        "Demand RD Day 2": st.column_config.NumberColumn(
            "Demand RD Day 2",
            min_value=0,
            max_value=100,
            step=1
        ),
        "Demand RD Day 3": st.column_config.NumberColumn(
            "Demand RD Day 3",
            min_value=0,
            max_value=100,
            step=1
        )
    },
    key="random_digit_editor"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

rd_columns = [
    "Lead Time RD",
    "Demand RD Day 1",
    "Demand RD Day 2",
    "Demand RD Day 3"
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
# FUNCTIONS
# =========================================================

def get_demand(random_digit):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 20:
        return 3

    elif 21 <= random_digit <= 55:
        return 4

    elif 56 <= random_digit <= 85:
        return 5

    elif 86 <= random_digit <= 100:
        return 6

    return None


def get_lead_time(random_digit):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 36:
        return 1

    elif 37 <= random_digit <= 78:
        return 2

    elif 79 <= random_digit <= 100:
        return 3

    return None


def show_rd(random_digit):
    return f"{int(random_digit):02d}"


# =========================================================
# SIMULATION
# =========================================================

simulation_results = []

for index, row in edited_df.iterrows():

    cycle = int(row["Cycle"])

    lead_time_rd = int(row["Lead Time RD"])

    demand_rds = [
        int(row["Demand RD Day 1"]),
        int(row["Demand RD Day 2"]),
        int(row["Demand RD Day 3"])
    ]

    # Lead time of this cycle
    lead_time = get_lead_time(lead_time_rd)

    # Demand is generated only for the days in the lead time
    daily_demands = []

    for day in range(lead_time):
        daily_demands.append(get_demand(demand_rds[day]))

    lead_time_demand = sum(daily_demands)

    result = {
        "Cycle": cycle,
        "Lead Time RD": show_rd(lead_time_rd),
        "Lead Time": lead_time
    }

    for day in range(3):

        result[f"RD Day {day + 1}"] = show_rd(demand_rds[day])

        if day < lead_time:
            result[f"Demand Day {day + 1}"] = str(daily_demands[day])
        else:
            result[f"Demand Day {day + 1}"] = "-"

    result["Lead Time Demand"] = lead_time_demand

    simulation_results.append(result)

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.dataframe(
    simulation_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

number_of_cycles = len(simulation_df)

total_lead_time_demand = simulation_df["Lead Time Demand"].sum()

average_lead_time_demand = (
    total_lead_time_demand / number_of_cycles
)

average_lead_time = simulation_df["Lead Time"].mean()

maximum_lead_time_demand = simulation_df["Lead Time Demand"].max()

minimum_lead_time_demand = simulation_df["Lead Time Demand"].min()

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Number of Cycles",
        number_of_cycles
    )

with col2:
    st.metric(
        "Total Lead Time Demand",
        total_lead_time_demand
    )

with col3:
    st.metric(
        "Average Lead Time Demand",
        f"{average_lead_time_demand:.2f}"
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Average Lead Time",
        f"{average_lead_time:.2f} days"
    )

with col5:
    st.metric(
        "Maximum Lead Time Demand",
        maximum_lead_time_demand
    )

with col6:
    st.metric(
        "Minimum Lead Time Demand",
        minimum_lead_time_demand
    )

# =========================================================
# GRAPH 1 - LEAD TIME DEMAND BY CYCLE
# =========================================================

st.subheader("📊 Lead Time Demand by Cycle")

fig1 = px.bar(
    simulation_df,
    x="Cycle",
    y="Lead Time Demand",
    text="Lead Time Demand",
    title="Lead Time Demand for Each Cycle"
)

fig1.update_traces(
    textposition="outside"
)

fig1.update_layout(
    xaxis_title="Cycle",
    yaxis_title="Lead Time Demand",
    xaxis=dict(dtick=1)
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - LEAD TIME BY CYCLE
# =========================================================

st.subheader("⏱️ Lead Time by Cycle")

fig2 = px.line(
    simulation_df,
    x="Cycle",
    y="Lead Time",
    markers=True,
    text="Lead Time",
    title="Lead Time for Each Cycle"
)

fig2.update_traces(
    textposition="top center"
)

fig2.update_layout(
    xaxis_title="Cycle",
    yaxis_title="Lead Time (days)",
    xaxis=dict(dtick=1),
    yaxis=dict(dtick=1)
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# GRAPH 3 - LEAD TIME FREQUENCY
# =========================================================

st.subheader("📦 Frequency of Lead Times")

lead_time_counts = (
    simulation_df["Lead Time"]
    .value_counts()
    .sort_index()
    .reset_index()
)

lead_time_counts.columns = ["Lead Time", "Number of Cycles"]

fig3 = px.bar(
    lead_time_counts,
    x="Lead Time",
    y="Number of Cycles",
    text="Number of Cycles",
    title="Number of Cycles for Each Lead Time"
)

fig3.update_traces(
    textposition="outside"
)

fig3.update_layout(
    xaxis_title="Lead Time (days)",
    yaxis_title="Number of Cycles",
    xaxis=dict(dtick=1)
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# =========================================================
# FINAL RESULTS
# =========================================================

st.subheader("✅ Final Results")

st.write(
    f"**Total Lead Time Demand for {number_of_cycles} cycles = "
    f"{total_lead_time_demand}**"
)

st.write(
    f"**Average Lead Time Demand = "
    f"{total_lead_time_demand} / {number_of_cycles} = "
    f"{average_lead_time_demand:.2f}**"
)

st.write(
    f"**Average Lead Time = {average_lead_time:.2f} days**"
)

# =========================================================
# FINAL ANSWER BOX
# =========================================================

st.success(
    f"Average Lead Time Demand after {number_of_cycles} cycles = "
    f"{average_lead_time_demand:.2f}"
)