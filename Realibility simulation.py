import random

import streamlit as st
import pandas as pd
import plotly.express as px

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Reliability Simulation",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Reliability Simulation")

st.write(
    "A milling machine has 3 bearings. The existing policy replaces a "
    "bearing only when it fails. The proposed policy replaces all three "
    "bearings whenever one bearing fails. Both policies are compared "
    "using the total cost per 10,000 bearing hours."
)

# =========================================================
# DISTRIBUTION DATA
# =========================================================

# Bearing life in hours (two digit random numbers 01-00)
life_values = [
    1000, 1100, 1200, 1300, 1400,
    1500, 1600, 1700, 1800, 1900
]

life_probabilities = [
    0.10, 0.13, 0.25, 0.13, 0.09,
    0.12, 0.02, 0.06, 0.05, 0.05
]

# Delay time of the mechanic in minutes (single digit random numbers)
delay_values = [5, 10, 15]

delay_probabilities = [0.6, 0.3, 0.1]

LIFE_SCALE = 100
DELAY_SCALE = 10

MAX_ROWS = 100

# Random digits given in the problem
given_random_digits = {
    "Bearing 1 - RD for Life":
        [67, 8, 49, 84, 44, 30, 10, 63, 2, 2],
    "Bearing 1 - RD for Delay":
        [2, 3, 1, 7, 8, 1, 2, 8, 3, 8],
    "Bearing 2 - RD for Life":
        [70, 43, 86, 93, 81, 44, 19, 51, 45, 12],
    "Bearing 2 - RD for Delay":
        [0, 7, 3, 1, 2, 8, 1, 1, 7, 8],
    "Bearing 3 - RD for Life":
        [76, 65, 61, 96, 65, 56, 11, 86, 57, 49, 36],
    "Bearing 3 - RD for Delay":
        [0, 2, 7, 1, 3, 3, 6, 3, 1, 4],
    "Proposed - RD for Delay":
        [3, 7, 5, 1, 4, 3, 7, 8, 8, 3]
}

life_columns = [
    "Bearing 1 - RD for Life",
    "Bearing 2 - RD for Life",
    "Bearing 3 - RD for Life"
]

delay_columns = [
    "Bearing 1 - RD for Delay",
    "Bearing 2 - RD for Delay",
    "Bearing 3 - RD for Delay",
    "Proposed - RD for Delay"
]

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


def range_text(random_range, scale):

    low, high = random_range

    # Single digit table: the last range (digit 0 = 10) is written 10-00
    if scale == DELAY_SCALE:

        if low == high:
            return f"{low}-00"

        return f"{low}-{high}"

    # Two digit table: 100 is written as 00
    if high == scale:
        return f"{low:02d}-00"

    return f"{low:02d}-{high:02d}"


def find_value(random_digit, values, ranges, scale):

    # 0 (i.e. 0 or 00) is treated as the last number (10 or 100)
    if random_digit == 0:
        random_digit = scale

    for value, (low, high) in zip(values, ranges):

        if low <= random_digit <= high:
            return value

    return None


def rupees(amount):

    return f"₹{amount:,.2f}"


def editor_height(rows):

    # Show up to about 10 rows and scroll for the remaining rows
    return min(400, 38 + 35 * rows)


life_cumulative, life_ranges = build_ranges(
    life_probabilities,
    LIFE_SCALE
)

delay_cumulative, delay_ranges = build_ranges(
    delay_probabilities,
    DELAY_SCALE
)

# =========================================================
# TABLE 1 - BEARING LIFE
# =========================================================

st.subheader("📊 Table 1 - Bearing Life Distribution")

life_df = pd.DataFrame({
    "Bearing Life (hours)": life_values,
    "Probability": life_probabilities,
    "Cumulative Probability": life_cumulative,
    "Random Digit Range": [
        range_text(r, LIFE_SCALE) for r in life_ranges
    ]
})

st.dataframe(
    life_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - DELAY TIME
# =========================================================

st.subheader("📊 Table 2 - Delay Time of the Mechanic")

delay_df = pd.DataFrame({
    "Delay Time (min)": delay_values,
    "Probability": delay_probabilities,
    "Cumulative Probability": delay_cumulative,
    "Random Digit Range": [
        range_text(r, DELAY_SCALE) for r in delay_ranges
    ]
})

st.dataframe(
    delay_df,
    width="stretch",
    hide_index=True
)

st.write(
    "Mechanic repair time: 20 min to change 1 bearing, 30 min for 2 "
    "bearings and 40 min for 3 bearings."
)

# =========================================================
# SIMULATION INPUTS
# =========================================================

st.subheader("⚙️ Simulation Inputs")

col1, col2, col3 = st.columns(3)

with col1:
    target_hours = st.number_input(
        "Bearing Hours Simulated per Bearing",
        min_value=1000,
        max_value=100000,
        value=10000,
        step=1000
    )

with col2:
    cost_per_bearing = st.number_input(
        "Cost of Each New Bearing (₹)",
        min_value=0.0,
        value=16.0,
        step=1.0,
        format="%.2f"
    )

with col3:
    random_seed = st.number_input(
        "Seed for generated random digits (after the given digits)",
        min_value=0,
        value=1,
        step=1
    )

col4, col5, col6, col7 = st.columns(4)

with col4:
    downtime_cost_per_minute = st.number_input(
        "Downtime Cost of the Mill (₹ per minute)",
        min_value=0.0,
        value=5.0,
        step=1.0,
        format="%.2f"
    )

with col5:
    mechanic_cost_per_hour = st.number_input(
        "Mechanic Cost (₹ per hour)",
        min_value=0.0,
        value=15.0,
        step=1.0,
        format="%.2f"
    )

with col6:
    repair_time_one_bearing = st.number_input(
        "Time to Change 1 Bearing (min)",
        min_value=1,
        value=20,
        step=1
    )

with col7:
    repair_time_three_bearings = st.number_input(
        "Time to Change 3 Bearings (min)",
        min_value=1,
        value=40,
        step=1
    )

target_hours = int(target_hours)

random_seed = int(random_seed)

# =========================================================
# DEFAULT RANDOM DIGITS
# =========================================================

# The first digits are the ones given in the problem.
# The remaining digits are generated with the seed, so the same
# seed always gives the same digits.

generator = random.Random(random_seed)

default_random_digits = {}

for column_name, given_digits in given_random_digits.items():

    if column_name in life_columns:
        highest_digit = 99
    else:
        highest_digit = 9

    extra_digits = [
        generator.randint(0, highest_digit)
        for _ in range(MAX_ROWS - len(given_digits))
    ]

    default_random_digits[column_name] = given_digits + extra_digits

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit in the table below and the whole "
    "simulation updates automatically. Life digits can be from 0 to 100 "
    "(0 is treated as 00 = 100) and delay digits from 0 to 10 "
    "(0 is treated as 10, i.e. a delay of 15 min). Only the rows needed "
    "to reach the simulated bearing hours are used; the remaining rows "
    "are kept ready in case you increase the bearing hours. The proposed "
    "method uses the same bearing life digits as the existing method."
)

random_digit_df = pd.DataFrame({
    "Row": range(1, MAX_ROWS + 1),
    **default_random_digits
})

column_config = {
    "Row": st.column_config.NumberColumn(
        "Row",
        disabled=True
    )
}

for column_name in life_columns:

    column_config[column_name] = st.column_config.NumberColumn(
        column_name,
        min_value=0,      # 0 is allowed (00 = 100)
        max_value=100,
        step=1
    )

for column_name in delay_columns:

    column_config[column_name] = st.column_config.NumberColumn(
        column_name,
        min_value=0,      # 0 is allowed (0 = 10)
        max_value=10,
        step=1
    )

edited_df = st.data_editor(
    random_digit_df,
    width="stretch",
    height=editor_height(len(random_digit_df)),
    hide_index=True,
    num_rows="fixed",
    column_config=column_config,
    key=f"reliability_digits_{random_seed}"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

all_digit_columns = life_columns + delay_columns

if edited_df[all_digit_columns].isna().any().any():
    st.error("❌ Please enter a random digit in every cell.")
    st.stop()

for column_name in life_columns:

    if any(
        int(value) < 0 or int(value) > LIFE_SCALE
        for value in edited_df[column_name]
    ):

        st.error(
            f"❌ {column_name} must be between 0 and 100. "
            "Please correct the value."
        )

        st.stop()

for column_name in delay_columns:

    if any(
        int(value) < 0 or int(value) > DELAY_SCALE
        for value in edited_df[column_name]
    ):

        st.error(
            f"❌ {column_name} must be between 0 and 10. "
            "Please correct the value."
        )

        st.stop()

digits = {
    column_name: [int(value) for value in edited_df[column_name]]
    for column_name in all_digit_columns
}

# =========================================================
# EXISTING METHOD - EACH BEARING IS REPLACED WHEN IT FAILS
# =========================================================

def simulate_bearing(life_digits, delay_digits):
    """
    Simulates one bearing until its cumulative life reaches the
    simulated bearing hours. Returns the rows or None if the
    random digits are not enough.
    """

    bearing_rows = []

    cumulative_life = 0

    index = 0

    while cumulative_life < target_hours:

        if index >= MAX_ROWS:
            return None

        life = find_value(
            life_digits[index],
            life_values,
            life_ranges,
            LIFE_SCALE
        )

        delay = find_value(
            delay_digits[index],
            delay_values,
            delay_ranges,
            DELAY_SCALE
        )

        cumulative_life += life

        bearing_rows.append({
            "RD for Life": f"{life_digits[index] % LIFE_SCALE:02d}",
            "Life": life,
            "RD for Delay": f"{delay_digits[index] % DELAY_SCALE}",
            "Delay": delay,
            "Cumulative Life": cumulative_life
        })

        index += 1

    return bearing_rows


existing_bearings = []

for bearing in range(1, 4):

    bearing_rows = simulate_bearing(
        digits[f"Bearing {bearing} - RD for Life"],
        digits[f"Bearing {bearing} - RD for Delay"]
    )

    if bearing_rows is None:

        st.error(
            "❌ The 100 random digit rows are not enough to reach the "
            "simulated bearing hours. Please reduce the bearing hours."
        )

        st.stop()

    existing_bearings.append(bearing_rows)

# Existing method table (Bearing 1, Bearing 2 and Bearing 3)
existing_row_count = max(len(rows) for rows in existing_bearings)

existing_table = []

for i in range(existing_row_count):

    table_row = {"SL No": i + 1}

    for bearing_number, bearing_rows in enumerate(
        existing_bearings,
        start=1
    ):

        for column_name in [
            "RD for Life",
            "Life",
            "RD for Delay",
            "Delay",
            "Cumulative Life"
        ]:

            if i < len(bearing_rows):
                value = bearing_rows[i][column_name]
            else:
                value = "-"

            table_row[f"B{bearing_number} {column_name}"] = value

    existing_table.append(table_row)

existing_df = pd.DataFrame(existing_table)

# Columns that contain "-" are shown as text
for column_name in existing_df.columns:

    if (existing_df[column_name] == "-").any():
        existing_df[column_name] = existing_df[column_name].astype(str)

# Totals of the existing method
existing_bearings_replaced = sum(
    len(rows) for rows in existing_bearings
)

existing_total_delay = sum(
    row["Delay"] for rows in existing_bearings for row in rows
)

existing_total_bearing_hours = sum(
    rows[-1]["Cumulative Life"] for rows in existing_bearings
)

existing_totals_df = pd.DataFrame({
    "Bearing": ["Bearing 1", "Bearing 2", "Bearing 3", "Total"],
    "Bearings Replaced": [
        len(rows) for rows in existing_bearings
    ] + [existing_bearings_replaced],
    "Total Bearing Life (hours)": [
        rows[-1]["Cumulative Life"] for rows in existing_bearings
    ] + [existing_total_bearing_hours],
    "Total Delay (min)": [
        sum(row["Delay"] for row in rows) for rows in existing_bearings
    ] + [existing_total_delay]
})

# Cost of the existing method (one bearing is changed at a time)
existing_repairs = existing_bearings_replaced

existing_bearing_cost = existing_bearings_replaced * cost_per_bearing

existing_delay_cost = existing_total_delay * downtime_cost_per_minute

existing_repair_downtime_cost = (
    existing_repairs
    * repair_time_one_bearing
    * downtime_cost_per_minute
)

existing_mechanic_hours = (
    existing_repairs * repair_time_one_bearing / 60
)

existing_mechanic_cost = (
    existing_mechanic_hours * mechanic_cost_per_hour
)

existing_total_cost = (
    existing_bearing_cost
    + existing_delay_cost
    + existing_repair_downtime_cost
    + existing_mechanic_cost
)

existing_cost_per_10000 = (
    existing_total_cost / existing_total_bearing_hours * 10000
)

# =========================================================
# PROPOSED METHOD - ALL 3 BEARINGS ARE REPLACED TOGETHER
# =========================================================

proposed_rows = []

proposed_cumulative = 0

proposed_index = 0

while proposed_cumulative < target_hours:

    if proposed_index >= MAX_ROWS:

        st.error(
            "❌ The 100 random digit rows are not enough to reach the "
            "simulated bearing hours. Please reduce the bearing hours."
        )

        st.stop()

    lives = [
        find_value(
            digits[f"Bearing {bearing} - RD for Life"][proposed_index],
            life_values,
            life_ranges,
            LIFE_SCALE
        )
        for bearing in range(1, 4)
    ]

    delay = find_value(
        digits["Proposed - RD for Delay"][proposed_index],
        delay_values,
        delay_ranges,
        DELAY_SCALE
    )

    first_failure = min(lives)

    proposed_cumulative += first_failure

    proposed_rows.append({
        "SL No": proposed_index + 1,
        "BL1": lives[0],
        "BL2": lives[1],
        "BL3": lives[2],
        "First Failure": first_failure,
        "Cumulative Failure": proposed_cumulative,
        "RD for Delay": (
            f"{digits['Proposed - RD for Delay'][proposed_index] % DELAY_SCALE}"
        ),
        "Delay": delay
    })

    proposed_index += 1

proposed_df = pd.DataFrame(proposed_rows)

# Totals of the proposed method
proposed_repairs = len(proposed_df)

proposed_bearings_replaced = proposed_repairs * 3

proposed_total_delay = int(proposed_df["Delay"].sum())

proposed_total_bearing_hours = proposed_cumulative * 3

proposed_bearing_cost = proposed_bearings_replaced * cost_per_bearing

proposed_delay_cost = proposed_total_delay * downtime_cost_per_minute

proposed_repair_downtime_cost = (
    proposed_repairs
    * repair_time_three_bearings
    * downtime_cost_per_minute
)

proposed_mechanic_hours = (
    proposed_repairs * repair_time_three_bearings / 60
)

proposed_mechanic_cost = (
    proposed_mechanic_hours * mechanic_cost_per_hour
)

proposed_total_cost = (
    proposed_bearing_cost
    + proposed_delay_cost
    + proposed_repair_downtime_cost
    + proposed_mechanic_cost
)

proposed_cost_per_10000 = (
    proposed_total_cost / proposed_total_bearing_hours * 10000
)

# =========================================================
# TABLE 3 - EXISTING METHOD (BEFORE)
# =========================================================

st.subheader("📋 Existing Method (Before) - Each Bearing Replaced When It Fails")

st.write(
    "Each bearing is simulated until its cumulative life reaches "
    f"{target_hours:,} hours. The mechanic changes one bearing at a time."
)

st.dataframe(
    existing_df,
    width="stretch",
    height=min(500, 38 + 35 * len(existing_df)),
    hide_index=True
)

st.dataframe(
    existing_totals_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 4 - PROPOSED METHOD
# =========================================================

st.subheader("📋 Proposed Method - All 3 Bearings Replaced When One Fails")

st.write(
    "First Failure = smallest of the three bearing lives. All three "
    "bearings are replaced at that time, and the cycle is repeated until "
    f"the cumulative failure time reaches {target_hours:,} hours."
)

st.dataframe(
    proposed_df,
    width="stretch",
    height=min(500, 38 + 35 * len(proposed_df)),
    hide_index=True
)

# =========================================================
# COST COMPARISON TABLE (BEFORE vs PROPOSED)
# =========================================================

st.subheader("💰 Cost Comparison - Before vs Proposed")

comparison_df = pd.DataFrame({
    "Particulars": [
        "Number of Mechanic Visits (repairs)",
        "Number of Bearings Replaced",
        "Total Delay for Mechanic (min)",
        "1) Cost of Bearings",
        "2) Delay for Mechanic (downtime while waiting)",
        "3) Downtime during Repair",
        "4) Mechanic Cost",
        "Total Cost",
        "Total Bearing Hours",
        "Cost per 10,000 Bearing Hours"
    ],
    "Existing Method (Before)": [
        f"{existing_repairs}",
        f"{existing_bearings_replaced}",
        f"{existing_total_delay}",
        rupees(existing_bearing_cost),
        rupees(existing_delay_cost),
        rupees(existing_repair_downtime_cost),
        rupees(existing_mechanic_cost),
        rupees(existing_total_cost),
        f"{existing_total_bearing_hours:,}",
        rupees(existing_cost_per_10000)
    ],
    "Proposed Method": [
        f"{proposed_repairs}",
        f"{proposed_bearings_replaced}",
        f"{proposed_total_delay}",
        rupees(proposed_bearing_cost),
        rupees(proposed_delay_cost),
        rupees(proposed_repair_downtime_cost),
        rupees(proposed_mechanic_cost),
        rupees(proposed_total_cost),
        f"{proposed_total_bearing_hours:,}",
        rupees(proposed_cost_per_10000)
    ]
})

st.dataframe(
    comparison_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

saving_per_10000 = existing_cost_per_10000 - proposed_cost_per_10000

saving_percentage = (saving_per_10000 / existing_cost_per_10000) * 100

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Existing - Cost per 10,000 Bearing Hours",
        rupees(existing_cost_per_10000)
    )

with col2:
    st.metric(
        "Proposed - Cost per 10,000 Bearing Hours",
        rupees(proposed_cost_per_10000)
    )

with col3:
    st.metric(
        "Difference (Existing − Proposed)",
        rupees(saving_per_10000)
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Existing - Total Cost",
        rupees(existing_total_cost)
    )

with col5:
    st.metric(
        "Proposed - Total Cost",
        rupees(proposed_total_cost)
    )

with col6:
    st.metric(
        "Saving (%)",
        f"{saving_percentage:.2f}%"
    )

# =========================================================
# GRAPH 1 - COST COMPONENTS
# =========================================================

st.subheader("📊 Total Cost by Component")

cost_components_df = pd.DataFrame({
    "Method": (
        ["Existing (Before)"] * 4 + ["Proposed"] * 4
    ),
    "Cost Component": [
        "Cost of Bearings",
        "Delay for Mechanic",
        "Downtime during Repair",
        "Mechanic Cost"
    ] * 2,
    "Amount (₹)": [
        existing_bearing_cost,
        existing_delay_cost,
        existing_repair_downtime_cost,
        existing_mechanic_cost,
        proposed_bearing_cost,
        proposed_delay_cost,
        proposed_repair_downtime_cost,
        proposed_mechanic_cost
    ]
})

fig1 = px.bar(
    cost_components_df,
    x="Method",
    y="Amount (₹)",
    color="Cost Component",
    title="Cost Components of the Existing and Proposed Methods"
)

fig1.update_layout(
    xaxis_title="Method",
    yaxis_title="Cost (₹)",
    barmode="stack"
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - COST PER 10,000 BEARING HOURS
# =========================================================

st.subheader("📉 Cost per 10,000 Bearing Hours")

cost_per_hours_df = pd.DataFrame({
    "Method": ["Existing (Before)", "Proposed"],
    "Cost per 10,000 Bearing Hours (₹)": [
        round(existing_cost_per_10000, 2),
        round(proposed_cost_per_10000, 2)
    ]
})

fig2 = px.bar(
    cost_per_hours_df,
    x="Method",
    y="Cost per 10,000 Bearing Hours (₹)",
    text="Cost per 10,000 Bearing Hours (₹)",
    title="Cost per 10,000 Bearing Hours"
)

fig2.update_traces(
    textposition="outside"
)

fig2.update_layout(
    xaxis_title="Method",
    yaxis_title="Cost (₹)"
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# FINAL RESULTS
# =========================================================

st.subheader("✅ Final Results")

st.write(
    f"**Existing Method: Total Cost = {rupees(existing_total_cost)} for "
    f"{existing_total_bearing_hours:,} bearing hours**"
)

st.write(
    f"**Existing Method: Cost for 10,000 Bearing Hours = "
    f"{rupees(existing_total_cost)} / {existing_total_bearing_hours:,} "
    f"× 10,000 = {rupees(existing_cost_per_10000)}**"
)

st.write(
    f"**Proposed Method: Total Cost = {rupees(proposed_total_cost)} for "
    f"{proposed_total_bearing_hours:,} bearing hours**"
)

st.write(
    f"**Proposed Method: Cost for 10,000 Bearing Hours = "
    f"{rupees(proposed_total_cost)} / {proposed_total_bearing_hours:,} "
    f"× 10,000 = {rupees(proposed_cost_per_10000)}**"
)

# =========================================================
# CONCLUSION
# =========================================================

if proposed_cost_per_10000 < existing_cost_per_10000:

    st.success(
        f"The proposed method is cheaper: "
        f"{rupees(proposed_cost_per_10000)} vs "
        f"{rupees(existing_cost_per_10000)} per 10,000 bearing hours "
        f"(saving of {rupees(saving_per_10000)}, "
        f"{saving_percentage:.2f}%). The proposal should be accepted."
    )

elif proposed_cost_per_10000 > existing_cost_per_10000:

    st.warning(
        f"The existing method is cheaper: "
        f"{rupees(existing_cost_per_10000)} vs "
        f"{rupees(proposed_cost_per_10000)} per 10,000 bearing hours. "
        f"The proposal should not be accepted."
    )

else:

    st.info(
        "Both methods have the same cost per 10,000 bearing hours."
    )