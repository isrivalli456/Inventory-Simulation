import random

import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="M and N Inventory",
    page_icon="📦",
    layout="wide"
)

st.title("📦 M and N Inventory")

# =========================================================
# DISTRIBUTION DATA
# =========================================================

# Daily demand (two digit random numbers 01-00)
demand_values = [0, 1, 2, 3, 4]

demand_probabilities = [0.10, 0.25, 0.35, 0.21, 0.09]

# Lead time in days (single digit random numbers 1-9, 0)
lead_time_values = [1, 2, 3]

lead_time_probabilities = [0.6, 0.3, 0.1]

DEMAND_SCALE = 100
LEAD_TIME_SCALE = 10

# Review period (N) is 5 days, so 20 cycles = 100 days (iterations)
REVIEW_PERIOD = 5
MAX_CYCLES = 20
MAX_DAYS = REVIEW_PERIOD * MAX_CYCLES

# Random digits given in the problem
given_demand_random_digits = [
    24, 35, 65, 81, 54,
    3, 87, 27, 73, 70,
    47, 45, 48, 17, 9,
    42, 87, 26, 36, 40,
    7, 63, 19, 88, 94
]

given_lead_time_random_digits = [5, 0, 3, 4, 8]

# =========================================================
# FUNCTIONS FOR CUMULATIVE PROBABILITY AND RANGES
# =========================================================

def build_ranges(probabilities, scale):
    """
    Returns the cumulative probabilities and the random digit
    ranges (low, high) for a list of probabilities.
    """

    cumulative = []
    ranges = []

    running_total = 0

    for probability in probabilities:

        low = running_total + 1

        running_total += round(probability * scale)

        cumulative.append(round(running_total / scale, 3))

        ranges.append((low, running_total))

    return cumulative, ranges


def range_text(random_range, width, scale):

    low, high = random_range

    # A range with only the last number is written as 0 or 00
    if low == high and high == scale:
        return f"{0:0{width}d}"

    # The last number (10 or 100) is written as 0 or 00
    if high == scale:
        return f"{low:0{width}d}-{0:0{width}d}"

    return f"{low:0{width}d}-{high:0{width}d}"


def find_value(random_digit, values, ranges, scale):

    # 0 (i.e. 0 or 00) is treated as the last number (10 or 100)
    if random_digit == 0:
        random_digit = scale

    for value, (low, high) in zip(values, ranges):

        if low <= random_digit <= high:
            return value

    return None


def editor_height(rows):

    # Show up to about 10 rows and scroll for the remaining rows
    return min(400, 38 + 35 * rows)


demand_cumulative, demand_ranges = build_ranges(
    demand_probabilities,
    DEMAND_SCALE
)

lead_time_cumulative, lead_time_ranges = build_ranges(
    lead_time_probabilities,
    LEAD_TIME_SCALE
)

# =========================================================
# SIMULATION INPUTS
# =========================================================

st.subheader("⚙️ Simulation Inputs")

col_a, col_b = st.columns(2)

with col_a:
    number_of_cycles = st.number_input(
        "Number of Cycles (5 days each, 20 cycles = 100 iterations)",
        min_value=1,
        max_value=MAX_CYCLES,
        value=MAX_CYCLES,
        step=1
    )

with col_b:
    random_seed = st.number_input(
        "Seed for generated random digits (after the given digits)",
        min_value=0,
        value=1,
        step=1
    )

number_of_cycles = int(number_of_cycles)

random_seed = int(random_seed)

total_days_simulated = number_of_cycles * REVIEW_PERIOD

col1, col2, col3, col4 = st.columns(4)

with col1:
    maximum_inventory = st.number_input(
        "Maximum Inventory Level (M)",
        min_value=1,
        value=11,
        step=1
    )

with col2:
    initial_inventory = st.number_input(
        "Initial Inventory (units)",
        min_value=0,
        value=3,
        step=1
    )

with col3:
    initial_order_quantity = st.number_input(
        "Initial Order Quantity (units)",
        min_value=0,
        value=8,
        step=1
    )

with col4:
    initial_order_arrival = st.number_input(
        "Initial Order Arrives in (days)",
        min_value=0,
        value=2,
        step=1
    )

st.info(
    f"Review period (N) = {REVIEW_PERIOD} days | "
    f"Number of cycles = {number_of_cycles} | "
    f"Total days simulated = {total_days_simulated}"
)

st.write(
    "Simulation of an inventory system with a maximum inventory level "
    f"(M) and a review period (N) of {REVIEW_PERIOD} days. Orders are "
    "placed at the close of business on the review day and received at "
    "the beginning of business as determined by the lead time. "
    "Shortages are backordered."
)

# =========================================================
# TABLE 1 - DEMAND DISTRIBUTION
# =========================================================

st.subheader("📊 Table 1 - Demand per Day")

demand_df = pd.DataFrame({
    "Demand": demand_values,
    "Probability": demand_probabilities,
    "Cumulative Probability": demand_cumulative,
    "Random Digit Range": [
        range_text(r, 2, DEMAND_SCALE) for r in demand_ranges
    ]
})

st.dataframe(
    demand_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - LEAD TIME DISTRIBUTION
# =========================================================

st.subheader("📊 Table 2 - Lead Time")

lead_time_df = pd.DataFrame({
    "Lead Time (days)": lead_time_values,
    "Probability": lead_time_probabilities,
    "Cumulative Probability": lead_time_cumulative,
    "Random Digit Range": [
        range_text(r, 1, LEAD_TIME_SCALE) for r in lead_time_ranges
    ]
})

st.dataframe(
    lead_time_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# DEFAULT RANDOM DIGITS
# =========================================================

# The first digits are the ones given in the problem.
# The remaining digits (up to 100 days) are generated with the
# seed, so the same seed always gives the same digits.

generator = random.Random(random_seed)

extra_demand_digits = [
    generator.randint(0, 99)
    for _ in range(MAX_DAYS - len(given_demand_random_digits))
]

extra_lead_time_digits = [
    generator.randint(0, 9)
    for _ in range(MAX_CYCLES - len(given_lead_time_random_digits))
]

all_demand_random_digits = (
    given_demand_random_digits + extra_demand_digits
)

all_lead_time_random_digits = (
    given_lead_time_random_digits + extra_lead_time_digits
)

default_demand_random_digits = (
    all_demand_random_digits[:total_days_simulated]
)

default_lead_time_random_digits = (
    all_lead_time_random_digits[:number_of_cycles]
)

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit in the tables below and the whole "
    "simulation updates automatically. Demand digits can be from 0 to "
    "100 (0 is treated as 00 = 100) and lead time digits from 0 to 10 "
    "(0 is treated as 10, i.e. the digit 0). The first 25 demand digits "
    "and the first 5 lead time digits are the ones given in the "
    "problem; the remaining digits are generated from the seed above."
)

# =========================================================
# DEMAND RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Demand")

demand_input_df = pd.DataFrame({
    "Cycle": [
        cycle
        for cycle in range(1, number_of_cycles + 1)
        for day in range(REVIEW_PERIOD)
    ],
    "Day": list(range(1, REVIEW_PERIOD + 1)) * number_of_cycles,
    "Random Digit": default_demand_random_digits
})

edited_demand_df = st.data_editor(
    demand_input_df,
    width="stretch",
    height=editor_height(len(demand_input_df)),
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Cycle": st.column_config.NumberColumn(
            "Cycle",
            disabled=True
        ),
        "Day": st.column_config.NumberColumn(
            "Day",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
            step=1
        )
    },
    key=f"demand_digits_{number_of_cycles}_{random_seed}"
)

# =========================================================
# LEAD TIME RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Lead Time (one per cycle)")

lead_time_input_df = pd.DataFrame({
    "Cycle": range(1, number_of_cycles + 1),
    "Random Digit": default_lead_time_random_digits
})

edited_lead_time_df = st.data_editor(
    lead_time_input_df,
    width="stretch",
    height=editor_height(len(lead_time_input_df)),
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Cycle": st.column_config.NumberColumn(
            "Cycle",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (0 = 10)
            max_value=10,
            step=1
        )
    },
    key=f"lead_time_digits_{number_of_cycles}_{random_seed}"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

if (
    edited_demand_df["Random Digit"].isna().any()
    or
    edited_lead_time_df["Random Digit"].isna().any()
):
    st.error("❌ Please enter a random digit in every cell.")
    st.stop()

demand_random_digits = [
    int(value)
    for value in edited_demand_df["Random Digit"]
]

lead_time_random_digits = [
    int(value)
    for value in edited_lead_time_df["Random Digit"]
]

if any(
    value < 0 or value > DEMAND_SCALE
    for value in demand_random_digits
):

    st.error(
        "❌ Demand random digits must be between 0 and 100. "
        "Please correct the value."
    )

    st.stop()

if any(
    value < 0 or value > LEAD_TIME_SCALE
    for value in lead_time_random_digits
):

    st.error(
        "❌ Lead time random digits must be between 0 and 10. "
        "Please correct the value."
    )

    st.stop()

# =========================================================
# SIMULATION
# =========================================================

# Orders that have been placed but have not arrived yet
pending_orders = []

if initial_order_quantity > 0:

    pending_orders.append({
        "quantity": int(initial_order_quantity),
        "days_left": int(initial_order_arrival)
    })

on_hand_inventory = int(initial_inventory)

backlog = 0

simulation_results = []

# Cycle 1 (Day 1, 2, 3, 4, 5), then Cycle 2 (Day 1, 2, 3, 4, 5), ...
for cycle in range(1, number_of_cycles + 1):

    for day in range(1, REVIEW_PERIOD + 1):

        overall_day = (cycle - 1) * REVIEW_PERIOD + day

        # -------------------------------------------------
        # ORDER ARRIVAL (beginning of business)
        # -------------------------------------------------

        arrived_units = sum(
            order["quantity"]
            for order in pending_orders
            if order["days_left"] == 0
        )

        pending_orders = [
            order
            for order in pending_orders
            if order["days_left"] > 0
        ]

        on_hand_inventory += arrived_units

        start_inventory = on_hand_inventory

        # -------------------------------------------------
        # DEMAND
        # -------------------------------------------------

        demand_rd = demand_random_digits[overall_day - 1]

        demand = find_value(
            demand_rd,
            demand_values,
            demand_ranges,
            DEMAND_SCALE
        )

        # -------------------------------------------------
        # ENDING INVENTORY AND SHORTAGE
        # (earlier shortages are backordered)
        # -------------------------------------------------

        required_units = demand + backlog

        if on_hand_inventory >= required_units:

            end_inventory = on_hand_inventory - required_units

            backlog = 0

        else:

            backlog = required_units - on_hand_inventory

            end_inventory = 0

        on_hand_inventory = end_inventory

        # -------------------------------------------------
        # CLOSE OF BUSINESS - DAYS UNTIL ORDER ARRIVES
        # -------------------------------------------------

        for order in pending_orders:
            order["days_left"] -= 1

        # -------------------------------------------------
        # REVIEW DAY - PLACE AN ORDER
        # -------------------------------------------------

        order_quantity = 0

        lead_time_rd_text = "-"

        lead_time_text = "-"

        if day == REVIEW_PERIOD:

            # Order = M - Ending Inventory + Shortage
            order_quantity = max(
                0,
                int(maximum_inventory) - end_inventory + backlog
            )

            lead_time_rd = lead_time_random_digits[cycle - 1]

            lead_time = find_value(
                lead_time_rd,
                lead_time_values,
                lead_time_ranges,
                LEAD_TIME_SCALE
            )

            pending_orders.append({
                "quantity": order_quantity,
                "days_left": lead_time
            })

            lead_time_rd_text = f"{lead_time_rd % LEAD_TIME_SCALE}"

            lead_time_text = str(lead_time)

        if pending_orders:
            days_until_arrival = str(
                min(order["days_left"] for order in pending_orders)
            )
        else:
            days_until_arrival = "-"

        simulation_results.append({
            "Cycle": cycle,
            "Day": day,
            "Overall Day": overall_day,
            "Start Inventory": start_inventory,
            "RD for Demand": f"{demand_rd % DEMAND_SCALE:02d}",
            "Demand": demand,
            "End Inventory": end_inventory,
            "Shortage": backlog,
            "Order Quantity": order_quantity,
            "RD for Lead Time": lead_time_rd_text,
            "Lead Time (days)": lead_time_text,
            "Days Until Order Arrives": days_until_arrival
        })

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.write(
    "End Inventory = Start Inventory − Demand − Earlier Shortage "
    "(minimum 0) | Order Quantity = M − End Inventory + Shortage"
)

st.dataframe(
    simulation_df,
    width="stretch",
    height=min(600, 38 + 35 * len(simulation_df)),
    hide_index=True
)

# =========================================================
# CYCLE SUMMARY
# =========================================================

st.subheader("🔁 Cycle Summary")

cycle_summary_df = (
    simulation_df
    .groupby("Cycle")
    .agg(
        total_demand=("Demand", "sum"),
        total_end_inventory=("End Inventory", "sum"),
        average_end_inventory=("End Inventory", "mean"),
        shortage_days=("Shortage", lambda s: int((s > 0).sum()))
    )
    .reset_index()
)

review_rows = simulation_df[
    simulation_df["Day"] == REVIEW_PERIOD
][["Cycle", "Order Quantity", "Lead Time (days)"]]

cycle_summary_df = cycle_summary_df.merge(
    review_rows,
    on="Cycle"
)

cycle_summary_df.columns = [
    "Cycle",
    "Total Demand",
    "Total Ending Inventory",
    "Average Ending Inventory",
    "Days with Shortage",
    "Order Placed",
    "Lead Time (days)"
]

cycle_summary_df["Average Ending Inventory"] = (
    cycle_summary_df["Average Ending Inventory"].round(2)
)

st.dataframe(
    cycle_summary_df,
    width="stretch",
    height=min(600, 38 + 35 * len(cycle_summary_df)),
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

total_days = len(simulation_df)

total_ending_inventory = int(simulation_df["End Inventory"].sum())

average_ending_inventory = total_ending_inventory / total_days

shortage_days = int((simulation_df["Shortage"] > 0).sum())

shortage_percentage = (shortage_days / total_days) * 100

maximum_shortage = int(simulation_df["Shortage"].max())

total_demand = int(simulation_df["Demand"].sum())

average_demand = total_demand / total_days

total_units_ordered = int(simulation_df["Order Quantity"].sum())

number_of_orders = int((simulation_df["Order Quantity"] > 0).sum())

maximum_ending_inventory = int(simulation_df["End Inventory"].max())

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Ending Inventory",
        f"{total_ending_inventory} units"
    )

with col2:
    st.metric(
        "Average Ending Inventory",
        f"{average_ending_inventory:.2f} units"
    )

with col3:
    st.metric(
        "Days with Shortage",
        shortage_days
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Shortage Days (%)",
        f"{shortage_percentage:.2f}%"
    )

with col5:
    st.metric(
        "Maximum Shortage",
        f"{maximum_shortage} units"
    )

with col6:
    st.metric(
        "Maximum Ending Inventory",
        f"{maximum_ending_inventory} units"
    )

col7, col8, col9 = st.columns(3)

with col7:
    st.metric(
        "Total Demand",
        f"{total_demand} units"
    )

with col8:
    st.metric(
        "Average Demand per Day",
        f"{average_demand:.2f} units"
    )

with col9:
    st.metric(
        "Total Units Ordered",
        f"{total_units_ordered} units ({number_of_orders} orders)"
    )

# =========================================================
# CHART SETTINGS (readable for up to 100 days)
# =========================================================

# Fewer tick marks and no labels when there are many days
tick_step = 1 if total_days <= 30 else 5

show_labels = total_days <= 30

# =========================================================
# GRAPH 1 - ENDING INVENTORY
# =========================================================

st.subheader("📉 Ending Inventory by Day")

fig1 = px.line(
    simulation_df,
    x="Overall Day",
    y="End Inventory",
    markers=show_labels,
    text="End Inventory" if show_labels else None,
    title="Ending Inventory for Each Day"
)

if show_labels:
    fig1.update_traces(
        textposition="top center"
    )

# Dotted line at the end of every review period
for review_day in range(
    REVIEW_PERIOD,
    total_days + 1,
    REVIEW_PERIOD
):
    fig1.add_vline(
        x=review_day + 0.5,
        line_dash="dot"
    )

fig1.update_layout(
    xaxis_title="Day",
    yaxis_title="Ending Inventory (units)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - DEMAND
# =========================================================

st.subheader("📊 Demand by Day")

fig2 = px.bar(
    simulation_df,
    x="Overall Day",
    y="Demand",
    text="Demand" if show_labels else None,
    title="Demand for Each Day"
)

if show_labels:
    fig2.update_traces(
        textposition="outside"
    )

fig2.update_layout(
    xaxis_title="Day",
    yaxis_title="Demand (units)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# GRAPH 3 - SHORTAGE
# =========================================================

st.subheader("⚠️ Shortage by Day")

fig3 = px.bar(
    simulation_df,
    x="Overall Day",
    y="Shortage",
    text="Shortage" if show_labels else None,
    title="Shortage (Backordered Units) at the End of Each Day"
)

if show_labels:
    fig3.update_traces(
        textposition="outside"
    )

fig3.update_layout(
    xaxis_title="Day",
    yaxis_title="Shortage (units)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# =========================================================
# GRAPH 4 - ORDERS PLACED
# =========================================================

st.subheader("🚚 Order Quantity by Cycle")

orders_df = simulation_df[
    simulation_df["Day"] == REVIEW_PERIOD
][["Cycle", "Order Quantity"]]

fig4 = px.bar(
    orders_df,
    x="Cycle",
    y="Order Quantity",
    text="Order Quantity",
    title="Order Placed at the End of Each Cycle"
)

fig4.update_traces(
    textposition="outside"
)

fig4.update_layout(
    xaxis_title="Cycle",
    yaxis_title="Order Quantity (units)",
    xaxis=dict(dtick=1)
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
    f"**Average Ending Inventory = "
    f"{total_ending_inventory} / {total_days} = "
    f"{average_ending_inventory:.2f} units**"
)

st.write(
    f"**Number of Days with Shortage = {shortage_days} "
    f"out of {total_days} days**"
)

if shortage_days > 0:

    shortage_day_list = simulation_df[
        simulation_df["Shortage"] > 0
    ]

    shortage_labels = [
        f"Day {int(row['Day'])} of Cycle {int(row['Cycle'])}"
        for index, row in shortage_day_list.iterrows()
    ]

    # Show only the first 15 shortage days if there are many
    shortage_text = ", ".join(shortage_labels[:15])

    if len(shortage_labels) > 15:
        shortage_text += f" ... and {len(shortage_labels) - 15} more"

    st.write(f"**Shortage occurred on:** {shortage_text}")

st.write(
    f"**Total Units Ordered = {total_units_ordered} units "
    f"in {number_of_orders} orders**"
)

# =========================================================
# FINAL ANSWER BOX
# =========================================================

st.success(
    f"Average Ending Inventory = {average_ending_inventory:.2f} units | "
    f"Days with Shortage = {shortage_days}"
)