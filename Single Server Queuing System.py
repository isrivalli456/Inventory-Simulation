import random

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Single Server Queuing System",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 Single Server Queuing System")

# =========================================================
# DISTRIBUTION DATA
# =========================================================

# Time between arrivals: 1 to 8 minutes, all equally likely
interarrival_values = [1, 2, 3, 4, 5, 6, 7, 8]

interarrival_probabilities = [0.125] * 8

# Service time: 1 to 6 minutes
service_values = [1, 2, 3, 4, 5, 6]

service_probabilities = [0.10, 0.20, 0.30, 0.25, 0.10, 0.05]

# Interarrival uses 3-digit random numbers (001-000),
# service time uses 2-digit random numbers (01-00)
INTERARRIVAL_SCALE = 1000
SERVICE_SCALE = 100

MAX_CUSTOMERS = 100

# Random digits given in the problem (first 20 customers)
given_arrival_random_digits = [
    913, 727, 15, 948, 309, 922, 753, 235, 302, 109,
    93, 607, 738, 359, 888, 106, 212, 493, 535
]

given_service_random_digits = [
    84, 10, 74, 53, 17, 79, 91, 67, 89, 38,
    32, 94, 79, 5, 79, 84, 52, 55, 30, 50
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


def range_text(random_range, width, scale):

    low, high = random_range

    # The last number (1000 or 100) is written as 000 or 00
    if high == scale:
        return f"{low:0{width}d}-{0:0{width}d}"

    return f"{low:0{width}d}-{high:0{width}d}"


def find_value(random_digit, values, ranges, scale):

    # 0 (i.e. 000 or 00) is treated as the last number (1000 or 100)
    if random_digit == 0:
        random_digit = scale

    for value, (low, high) in zip(values, ranges):

        if low <= random_digit <= high:
            return value

    return None


def editor_height(rows):

    # Show up to about 10 rows and scroll for the remaining rows
    return min(400, 38 + 35 * rows)


interarrival_cumulative, interarrival_ranges = build_ranges(
    interarrival_probabilities,
    INTERARRIVAL_SCALE
)

service_cumulative, service_ranges = build_ranges(
    service_probabilities,
    SERVICE_SCALE
)

# =========================================================
# SIMULATION INPUTS
# =========================================================

st.subheader("⚙️ Simulation Inputs")

col_a, col_b = st.columns(2)

with col_a:
    number_of_customers = st.number_input(
        "Number of Customers (iterations, maximum 100)",
        min_value=2,
        max_value=MAX_CUSTOMERS,
        value=MAX_CUSTOMERS,
        step=1
    )

with col_b:
    random_seed = st.number_input(
        "Seed for generated random digits (customers 21 to 100)",
        min_value=0,
        value=1,
        step=1
    )

number_of_customers = int(number_of_customers)

random_seed = int(random_seed)

st.write(
    f"Simulation of the arrival and service of {number_of_customers} "
    "customers at one checkout counter (single-server queue) using the "
    "Monte Carlo method."
)

# =========================================================
# TABLE 1 - INTER-ARRIVAL TIME
# =========================================================

st.subheader("📊 Table 1 - Inter-Arrival Time Distribution")

interarrival_df = pd.DataFrame({
    "Time (min)": interarrival_values,
    "Probability": interarrival_probabilities,
    "Cumulative Probability": interarrival_cumulative,
    "Random Digit Assignment": [
        range_text(r, 3, INTERARRIVAL_SCALE)
        for r in interarrival_ranges
    ]
})

st.dataframe(
    interarrival_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - SERVICE TIME
# =========================================================

st.subheader("📊 Table 2 - Service Time Distribution")

service_df = pd.DataFrame({
    "Service Time (min)": service_values,
    "Probability": service_probabilities,
    "Cumulative Probability": service_cumulative,
    "Random Digit Assignment": [
        range_text(r, 2, SERVICE_SCALE)
        for r in service_ranges
    ]
})

st.dataframe(
    service_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# DEFAULT RANDOM DIGITS
# =========================================================

# The first digits are the ones given in the problem.
# The remaining digits (up to 100 customers) are generated with
# the seed, so the same seed always gives the same digits.

generator = random.Random(random_seed)

extra_arrival_digits = [
    generator.randint(0, 999)
    for _ in range(MAX_CUSTOMERS - 1 - len(given_arrival_random_digits))
]

extra_service_digits = [
    generator.randint(0, 99)
    for _ in range(MAX_CUSTOMERS - len(given_service_random_digits))
]

all_arrival_random_digits = (
    given_arrival_random_digits + extra_arrival_digits
)

all_service_random_digits = (
    given_service_random_digits + extra_service_digits
)

default_arrival_random_digits = (
    all_arrival_random_digits[:number_of_customers - 1]
)

default_service_random_digits = (
    all_service_random_digits[:number_of_customers]
)

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit in the tables below and the whole "
    "simulation updates automatically. Inter-arrival digits can be from "
    "0 to 1000 (0 is treated as 000 = 1000) and service digits from 0 "
    "to 100 (0 is treated as 00 = 100). The first 19 inter-arrival "
    "digits and the first 20 service digits are the ones given in the "
    "problem; the remaining digits are generated from the seed above."
)

# =========================================================
# ARRIVAL RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Time Between Arrivals")

arrival_input_df = pd.DataFrame({
    "Customer": range(2, number_of_customers + 1),
    "Random Digit": default_arrival_random_digits
})

edited_arrival_df = st.data_editor(
    arrival_input_df,
    width="stretch",
    height=editor_height(len(arrival_input_df)),
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Customer": st.column_config.NumberColumn(
            "Customer",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (000 = 1000)
            max_value=1000,
            step=1
        )
    },
    key=f"arrival_digits_{number_of_customers}_{random_seed}"
)

# =========================================================
# SERVICE RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Service Time")

service_input_df = pd.DataFrame({
    "Customer": range(1, number_of_customers + 1),
    "Random Digit": default_service_random_digits
})

edited_service_df = st.data_editor(
    service_input_df,
    width="stretch",
    height=editor_height(len(service_input_df)),
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Customer": st.column_config.NumberColumn(
            "Customer",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
            step=1
        )
    },
    key=f"service_digits_{number_of_customers}_{random_seed}"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

if (
    edited_arrival_df["Random Digit"].isna().any()
    or
    edited_service_df["Random Digit"].isna().any()
):
    st.error("❌ Please enter a random digit in every cell.")
    st.stop()

arrival_random_digits = [
    int(value)
    for value in edited_arrival_df["Random Digit"]
]

service_random_digits = [
    int(value)
    for value in edited_service_df["Random Digit"]
]

if any(
    value < 0 or value > INTERARRIVAL_SCALE
    for value in arrival_random_digits
):

    st.error(
        "❌ Arrival random digits must be between 0 and 1000. "
        "Please correct the value."
    )

    st.stop()

if any(
    value < 0 or value > SERVICE_SCALE
    for value in service_random_digits
):

    st.error(
        "❌ Service random digits must be between 0 and 100. "
        "Please correct the value."
    )

    st.stop()

# =========================================================
# CALCULATE ARRIVAL TIMES
# =========================================================

arrival_times = [0]
time_between_arrivals = [0]

for random_digit in arrival_random_digits:

    interarrival = find_value(
        random_digit,
        interarrival_values,
        interarrival_ranges,
        INTERARRIVAL_SCALE
    )

    time_between_arrivals.append(interarrival)

    arrival_times.append(arrival_times[-1] + interarrival)

# =========================================================
# SIMULATION
# =========================================================

server_free_at = 0

simulation_results = []

for i in range(number_of_customers):

    customer = i + 1

    arrival_time = arrival_times[i]

    # -----------------------------------------------------
    # RANDOM DIGIT FOR INTER-ARRIVAL TIME
    # -----------------------------------------------------

    if i == 0:
        arrival_rd = "-"
    else:
        arrival_rd = (
            f"{arrival_random_digits[i - 1] % INTERARRIVAL_SCALE:03d}"
        )

    # -----------------------------------------------------
    # SERVICE TIME
    # -----------------------------------------------------

    service_rd = service_random_digits[i]

    service_time = find_value(
        service_rd,
        service_values,
        service_ranges,
        SERVICE_SCALE
    )

    # -----------------------------------------------------
    # SERVICE START (customer and server must both be ready)
    # -----------------------------------------------------

    service_start = max(arrival_time, server_free_at)

    # -----------------------------------------------------
    # WAITING TIME AND SERVER IDLE TIME
    # -----------------------------------------------------

    waiting_time = service_start - arrival_time

    server_idle_time = max(0, arrival_time - server_free_at)

    # -----------------------------------------------------
    # SERVICE END
    # -----------------------------------------------------

    service_end = service_start + service_time

    server_free_at = service_end

    simulation_results.append({
        "Customer": customer,
        "RD for IAT": arrival_rd,
        "Inter-Arrival Time": time_between_arrivals[i],
        "Arrival Time": arrival_time,
        "Service Start": service_start,
        "RD for Service": f"{service_rd % SERVICE_SCALE:02d}",
        "Service Time": service_time,
        "Service End": service_end,
        "Waiting Time": waiting_time,
        "Server Idle Time": server_idle_time
    })

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.write(
    "Waiting Time = Service Start − Arrival Time | "
    "Server Idle Time = Arrival Time − Previous Service End "
    "(when positive)"
)

# The first customer has no inter-arrival time
display_df = simulation_df.copy()

display_df["Inter-Arrival Time"] = (
    display_df["Inter-Arrival Time"].astype(str)
)

display_df.loc[0, "Inter-Arrival Time"] = "-"

st.dataframe(
    display_df,
    width="stretch",
    height=min(600, 38 + 35 * len(display_df)),
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

total_waiting_time = simulation_df["Waiting Time"].sum()

average_waiting_time = total_waiting_time / number_of_customers

customers_who_waited = int((simulation_df["Waiting Time"] > 0).sum())

probability_of_waiting = customers_who_waited / number_of_customers

maximum_waiting_time = simulation_df["Waiting Time"].max()

total_simulation_time = simulation_df["Service End"].max()

total_idle_time = simulation_df["Server Idle Time"].sum()

server_busy_time = simulation_df["Service Time"].sum()

server_utilization = (server_busy_time / total_simulation_time) * 100

server_idle_percentage = (total_idle_time / total_simulation_time) * 100

average_service_time = simulation_df["Service Time"].mean()

average_interarrival_time = (
    sum(time_between_arrivals[1:]) / (number_of_customers - 1)
)

average_time_in_system = (
    (simulation_df["Waiting Time"] + simulation_df["Service Time"])
    .mean()
)

# =========================================================
# EVENT LIST (TIME ADVANCE)
# =========================================================

events = []

for index, row in simulation_df.iterrows():

    # Departure is processed before an arrival at the same time
    events.append((row["Arrival Time"], 1, "Arrival", row["Customer"]))
    events.append((row["Service End"], 0, "Departure", row["Customer"]))

events.sort(key=lambda event: (event[0], event[1], event[3]))

event_rows = []

customers_in_system = 0

for clock, order, event_type, customer in events:

    if event_type == "Arrival":
        customers_in_system += 1
    else:
        customers_in_system -= 1

    event_rows.append({
        "Clock Time": clock,
        "Event": event_type,
        "Customer": customer,
        "Customers in System": customers_in_system,
        "Queue Length": max(0, customers_in_system - 1),
        "Server Status": "Busy" if customers_in_system > 0 else "Idle"
    })

event_df = pd.DataFrame(event_rows)

maximum_queue_length = event_df["Queue Length"].max()

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Waiting Time",
        f"{total_waiting_time} min"
    )

with col2:
    st.metric(
        "Average Waiting Time",
        f"{average_waiting_time:.2f} min"
    )

with col3:
    st.metric(
        "Server Utilization",
        f"{server_utilization:.2f}%"
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Total Simulation Time",
        f"{total_simulation_time} min"
    )

with col5:
    st.metric(
        "Server Busy Time",
        f"{server_busy_time} min"
    )

with col6:
    st.metric(
        "Server Idle Time",
        f"{total_idle_time} min"
    )

col7, col8, col9 = st.columns(3)

with col7:
    st.metric(
        "Probability of Waiting",
        f"{probability_of_waiting:.2f}"
    )

with col8:
    st.metric(
        "Maximum Waiting Time",
        f"{maximum_waiting_time} min"
    )

with col9:
    st.metric(
        "Maximum Queue Length",
        maximum_queue_length
    )

# =========================================================
# EVENT LIST TABLE
# =========================================================

st.subheader("🕒 Event List (Time Advance)")

st.write(
    "The simulation clock moves from one event to the next event "
    "(arrival or departure) in time order."
)

st.dataframe(
    event_df,
    width="stretch",
    height=min(600, 38 + 35 * len(event_df)),
    hide_index=True
)

# =========================================================
# CHART SETTINGS (readable for up to 100 customers)
# =========================================================

# Fewer tick marks and no bar labels when there are many customers
tick_step = 1 if number_of_customers <= 30 else 5

show_bar_labels = number_of_customers <= 30

# =========================================================
# GRAPH 1 - WAITING TIME
# =========================================================

st.subheader("⏳ Waiting Time by Customer")

fig1 = px.bar(
    simulation_df,
    x="Customer",
    y="Waiting Time",
    text="Waiting Time" if show_bar_labels else None,
    title="Waiting Time of Each Customer"
)

if show_bar_labels:
    fig1.update_traces(
        textposition="outside"
    )

fig1.update_layout(
    xaxis_title="Customer",
    yaxis_title="Waiting Time (minutes)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - SERVICE TIME
# =========================================================

st.subheader("⏱️ Service Time by Customer")

fig2 = px.bar(
    simulation_df,
    x="Customer",
    y="Service Time",
    text="Service Time" if show_bar_labels else None,
    title="Service Time of Each Customer"
)

if show_bar_labels:
    fig2.update_traces(
        textposition="outside"
    )

fig2.update_layout(
    xaxis_title="Customer",
    yaxis_title="Service Time (minutes)",
    xaxis=dict(dtick=tick_step)
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# GRAPH 3 - SERVICE TIMELINE
# =========================================================

st.subheader("📅 Service Timeline")

fig3 = go.Figure()

fig3.add_trace(go.Bar(
    y=simulation_df["Customer"],
    x=simulation_df["Service Time"],
    base=simulation_df["Service Start"],
    orientation="h",
    name="Service",
    text=simulation_df["Service Time"] if show_bar_labels else None,
    textposition="inside"
))

fig3.add_trace(go.Scatter(
    y=simulation_df["Customer"],
    x=simulation_df["Arrival Time"],
    mode="markers",
    name="Arrival",
    marker=dict(symbol="diamond", size=8)
))

fig3.update_layout(
    title="Arrival and Service of Each Customer",
    xaxis_title="Time (minutes)",
    yaxis_title="Customer",
    yaxis=dict(autorange="reversed", dtick=tick_step),
    height=max(450, 10 * number_of_customers)
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# =========================================================
# GRAPH 4 - SERVER BUSY VS IDLE
# =========================================================

st.subheader("🧑‍💼 Server Busy vs Idle Time")

utilization_df = pd.DataFrame({
    "Status": ["Busy", "Idle"],
    "Time (min)": [server_busy_time, total_idle_time]
})

fig4 = px.pie(
    utilization_df,
    names="Status",
    values="Time (min)",
    title="Server Utilization"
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
    f"**Number of Customers Simulated = {number_of_customers}**"
)

st.write(
    f"**Average Waiting Time = "
    f"{total_waiting_time} / {number_of_customers} = "
    f"{average_waiting_time:.2f} minutes**"
)

st.write(
    f"**Total Simulation Time = {total_simulation_time} minutes**"
)

st.write(
    f"**Total Server Idle Time = {total_idle_time} minutes**"
)

st.write(
    f"**Server Busy Time = {total_simulation_time} − {total_idle_time} "
    f"= {server_busy_time} minutes**"
)

st.write(
    f"**Server Utilization = "
    f"({server_busy_time} / {total_simulation_time}) × 100 = "
    f"{server_utilization:.2f}%**"
)

st.write(
    f"**Server Idle Percentage = {server_idle_percentage:.2f}%**"
)

st.write(
    f"**Average Service Time = {average_service_time:.2f} minutes**"
)

st.write(
    f"**Average Inter-Arrival Time = "
    f"{average_interarrival_time:.2f} minutes**"
)

st.write(
    f"**Average Time Spent in the System = "
    f"{average_time_in_system:.2f} minutes**"
)

# =========================================================
# FINAL ANSWER BOX
# =========================================================

st.success(
    f"Average Waiting Time = {average_waiting_time:.2f} min | "
    f"Server Utilization = {server_utilization:.2f}%"
)