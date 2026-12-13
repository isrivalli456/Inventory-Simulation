import random

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Two Server Queuing System",
    page_icon="☎️",
    layout="wide"
)

# =========================================================
# TITLE
# =========================================================

st.title("☎️ Two Server Queuing System")

MAX_CUSTOMERS = 100

# Random digits for time between arrivals (customers 2 to 100)
# The first 9 digits are the ones given in the problem
all_arrival_random_digits = [
    26, 98, 90, 26, 42, 74, 80, 68, 22,
    47, 82, 19, 63, 95, 28, 71, 54, 36, 89,
    12, 76, 43, 91, 25, 68, 34, 57, 99, 16,
    84, 31, 72, 49, 65, 23, 88, 41, 59, 14,
    93, 27, 61, 38, 79, 52, 18, 86, 44, 97,
    33, 74, 21, 56, 83, 11, 69, 42, 94, 26,
    78, 35, 62, 17, 87, 48, 53, 92, 29, 66,
    15, 81, 39, 73, 24, 96, 51, 32, 85, 46,
    67, 13, 58, 98, 37, 75, 22, 64, 45, 90,
    55, 30, 77, 20, 70, 40, 60, 10, 50, 80
]

# Random digits for service time given in the problem (customers 1 to 10)
given_service_random_digits = [
    95, 21, 51, 92, 89,
    38, 13, 61, 50, 49
]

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
        "Seed for generated service random digits (customers 11 to 100)",
        min_value=0,
        value=1,
        step=1
    )

number_of_customers = int(number_of_customers)

random_seed = int(random_seed)

st.write(
    f"Simulation of arrival and service of {number_of_customers} "
    "customers using the Monte Carlo method."
)

# =========================================================
# TABLE 1 - TIME BETWEEN ARRIVALS
# =========================================================

st.subheader("📊 Table 1 - Time Between Arrivals")

arrival_distribution = pd.DataFrame({
    "Time Between Arrival": [1, 2, 3, 4],
    "Probability": [0.25, 0.40, 0.20, 0.15],
    "Cumulative Probability": [0.25, 0.65, 0.85, 1.00],
    "Random Digit Range": [
        "01-25",
        "26-65",
        "66-85",
        "86-00"
    ]
})

st.dataframe(
    arrival_distribution,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - ABEL SERVICE DISTRIBUTION
# =========================================================

st.subheader("📊 Table 2 - Abel Service Time")

abel_distribution = pd.DataFrame({
    "Service Time": [2, 3, 4, 5],
    "Probability": [0.30, 0.28, 0.25, 0.17],
    "Cumulative Probability": [0.30, 0.58, 0.83, 1.00],
    "Random Digit Range": [
        "01-30",
        "31-58",
        "59-83",
        "84-00"
    ]
})

st.dataframe(
    abel_distribution,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 3 - BACKUP SERVICE DISTRIBUTION
# =========================================================

st.subheader("📊 Table 3 - Backup Service Time")

backup_distribution = pd.DataFrame({
    "Service Time": [3, 4, 5, 6],
    "Probability": [0.35, 0.25, 0.20, 0.20],
    "Cumulative Probability": [0.35, 0.60, 0.80, 1.00],
    "Random Digit Range": [
        "01-35",
        "36-60",
        "61-80",
        "81-00"
    ]
})

st.dataframe(
    backup_distribution,
    width="stretch",
    hide_index=True
)

# =========================================================
# DEFAULT RANDOM DIGITS
# =========================================================

# Service digits after the given 10 are generated with the seed,
# so the same seed always gives the same digits.

generator = random.Random(random_seed)

extra_service_digits = [
    generator.randint(0, 99)
    for _ in range(MAX_CUSTOMERS - len(given_service_random_digits))
]

all_service_random_digits = (
    given_service_random_digits + extra_service_digits
)

default_arrival_random_digits = (
    all_arrival_random_digits[:number_of_customers - 1]
)

default_service_random_digits = (
    all_service_random_digits[:number_of_customers]
)


def editor_height(rows):

    # Show up to about 10 rows and scroll for the remaining rows
    return min(400, 38 + 35 * rows)


# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit in the tables below and the whole "
    "simulation updates automatically. Digits can be from 0 to 100 "
    "(0 is treated as 00 = 100)."
)

# =========================================================
# ARRIVAL RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Time Between Arrival")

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
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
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
    value < 0 or value > 100
    for value in arrival_random_digits
):

    st.error(
        "❌ Arrival random digits must be between 0 and 100. "
        "Please correct the highlighted value."
    )

    st.stop()

if any(
    value < 0 or value > 100
    for value in service_random_digits
):

    st.error(
        "❌ Service random digits must be between 0 and 100. "
        "Please correct the highlighted value."
    )

    st.stop()

# =========================================================
# FUNCTIONS
# =========================================================

def get_interarrival_time(random_digit):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 25:
        return 1

    elif 26 <= random_digit <= 65:
        return 2

    elif 66 <= random_digit <= 85:
        return 3

    elif 86 <= random_digit <= 100:
        return 4

    return None


def get_abel_service_time(random_digit):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 30:
        return 2

    elif 31 <= random_digit <= 58:
        return 3

    elif 59 <= random_digit <= 83:
        return 4

    elif 84 <= random_digit <= 100:
        return 5

    return None


def get_backup_service_time(random_digit):

    # 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 35:
        return 3

    elif 36 <= random_digit <= 60:
        return 4

    elif 61 <= random_digit <= 80:
        return 5

    elif 81 <= random_digit <= 100:
        return 6

    return None


# =========================================================
# CALCULATE ARRIVAL TIMES
# =========================================================

arrival_times = [0]
time_between_arrivals = [0]

for random_digit in arrival_random_digits:

    interarrival = get_interarrival_time(random_digit)

    time_between_arrivals.append(interarrival)

    next_arrival = arrival_times[-1] + interarrival

    arrival_times.append(next_arrival)

# =========================================================
# SIMULATION VARIABLES
# =========================================================

abel_free_at = 0
backup_free_at = 0

abel_busy_time = 0
backup_busy_time = 0

simulation_results = []

# =========================================================
# SIMULATE ALL CUSTOMERS
# =========================================================

for i in range(number_of_customers):

    customer = i + 1

    arrival_time = arrival_times[i]

    # -----------------------------------------------------
    # ARRIVAL RANDOM DIGIT
    # -----------------------------------------------------

    if i == 0:
        arrival_rd = "-"
    else:
        arrival_rd = f"{arrival_random_digits[i - 1] % 100:02d}"

    # -----------------------------------------------------
    # SERVICE RANDOM DIGIT
    # -----------------------------------------------------

    service_rd = service_random_digits[i]

    # -----------------------------------------------------
    # POSSIBLE SERVICE TIMES
    # -----------------------------------------------------

    abel_service = get_abel_service_time(service_rd)

    backup_service = get_backup_service_time(service_rd)

    # -----------------------------------------------------
    # SERVER SELECTION
    # -----------------------------------------------------

    # CASE 1:
    # Both servers are idle

    if (
        abel_free_at <= arrival_time
        and
        backup_free_at <= arrival_time
    ):

        server = "Abel"

        service_start = arrival_time

    # CASE 2:
    # Only Abel is idle

    elif abel_free_at <= arrival_time:

        server = "Abel"

        service_start = arrival_time

    # CASE 3:
    # Only Backup is idle

    elif backup_free_at <= arrival_time:

        server = "Backup"

        service_start = arrival_time

    # CASE 4:
    # Both servers are busy
    # Customer goes to the server who becomes free first

    else:

        if abel_free_at <= backup_free_at:

            server = "Abel"

            service_start = abel_free_at

        else:

            server = "Backup"

            service_start = backup_free_at

    # -----------------------------------------------------
    # SERVICE TIME AND SERVICE END
    # -----------------------------------------------------

    if server == "Abel":

        service_time = abel_service

        service_end = service_start + service_time

        abel_busy_time += service_time

        abel_free_at = service_end

    else:

        service_time = backup_service

        service_end = service_start + service_time

        backup_busy_time += service_time

        backup_free_at = service_end

    # -----------------------------------------------------
    # WAITING TIME
    # -----------------------------------------------------

    waiting_time = service_start - arrival_time

    # -----------------------------------------------------
    # STORE RESULT
    # -----------------------------------------------------

    simulation_results.append({
        "Serial Number": customer,
        "Random Digit": arrival_rd,
        "Time Between Arrival": time_between_arrivals[i],
        "Arrival Time": arrival_time,
        "Service RD Abel": f"{service_rd % 100:02d}",
        "Service RD Backup": f"{service_rd % 100:02d}",
        "Server": server,
        "Service Start": service_start,
        "Service Time": service_time,
        "Service End": service_end,
        "Waiting Time": waiting_time
    })

# =========================================================
# CREATE SIMULATION DATAFRAME
# =========================================================

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# CALCULATE FREE TIME
# =========================================================

final_simulation_time = simulation_df["Service End"].max()

abel_free_time = (
    final_simulation_time - abel_busy_time
)

backup_free_time = (
    final_simulation_time - backup_busy_time
)

# =========================================================
# CALCULATE WAITING TIME
# =========================================================

total_waiting_time = simulation_df["Waiting Time"].sum()

average_waiting_time = (
    total_waiting_time /
    len(simulation_df)
)

# =========================================================
# CALCULATE UTILIZATION
# =========================================================

abel_utilization = (
    abel_busy_time /
    final_simulation_time
) * 100

backup_utilization = (
    backup_busy_time /
    final_simulation_time
) * 100

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.dataframe(
    simulation_df,
    width="stretch",
    height=min(600, 38 + 35 * len(simulation_df)),
    hide_index=True
)

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:

    st.metric(
        "Average Waiting Time",
        f"{average_waiting_time:.2f} min"
    )

with col2:

    st.metric(
        "Abel Utilization",
        f"{abel_utilization:.2f}%"
    )

with col3:

    st.metric(
        "Backup Utilization",
        f"{backup_utilization:.2f}%"
    )

col4, col5, col6 = st.columns(3)

with col4:

    st.metric(
        "Total Waiting Time",
        f"{total_waiting_time:.2f} min"
    )

with col5:

    st.metric(
        "Abel Free Time",
        f"{abel_free_time:.2f} min"
    )

with col6:

    st.metric(
        "Backup Free Time",
        f"{backup_free_time:.2f} min"
    )

# =========================================================
# CHART SETTINGS (readable for up to 100 customers)
# =========================================================

# Wider graphs and fewer tick marks when there are many customers
if number_of_customers <= 30:

    figure_size = (6.4, 4.8)

    x_ticks = list(simulation_df["Serial Number"])

else:

    figure_size = (12, 4.8)

    x_ticks = [1] + list(range(5, number_of_customers + 1, 5))

# =========================================================
# GRAPH 1 - WAITING TIME
# =========================================================

st.subheader("⏳ Waiting Time by Customer")

fig1, ax1 = plt.subplots(figsize=figure_size)

ax1.bar(
    simulation_df["Serial Number"],
    simulation_df["Waiting Time"]
)

ax1.set_xlabel("Customer")
ax1.set_ylabel("Waiting Time (minutes)")
ax1.set_title("Waiting Time by Customer")

ax1.set_xticks(x_ticks)

ax1.grid(axis="y")

st.pyplot(fig1)

# =========================================================
# GRAPH 2 - SERVICE TIME
# =========================================================

st.subheader("⏱️ Service Time by Customer")

fig2, ax2 = plt.subplots(figsize=figure_size)

ax2.bar(
    simulation_df["Serial Number"],
    simulation_df["Service Time"]
)

ax2.set_xlabel("Customer")
ax2.set_ylabel("Service Time (minutes)")
ax2.set_title("Service Time by Customer")

ax2.set_xticks(x_ticks)

ax2.grid(axis="y")

st.pyplot(fig2)

# =========================================================
# GRAPH 3 - SERVER ASSIGNMENT
# =========================================================

st.subheader("👥 Server Assignment")

server_counts = simulation_df["Server"].value_counts()

fig3, ax3 = plt.subplots()

ax3.bar(
    server_counts.index,
    server_counts.values
)

ax3.set_xlabel("Server")
ax3.set_ylabel("Number of Customers")
ax3.set_title("Customers Served by Each Server")

ax3.grid(axis="y")

st.pyplot(fig3)

# =========================================================
# FINAL RESULTS
# =========================================================

st.subheader("✅ Final Results")

st.write(
    f"**Number of Customers Simulated = {number_of_customers}**"
)

st.write(
    f"**Average Waiting Time = "
    f"{average_waiting_time:.2f} minutes**"
)

st.write(
    f"**Abel Free Time = "
    f"{abel_free_time:.2f} minutes**"
)

st.write(
    f"**Backup Free Time = "
    f"{backup_free_time:.2f} minutes**"
)

st.write(
    f"**Abel Utilization = "
    f"{abel_utilization:.2f}%**"
)

st.write(
    f"**Backup Utilization = "
    f"{backup_utilization:.2f}%**"
)

# =========================================================
# FINAL SUCCESS MESSAGE
# =========================================================

st.success(
    f"Average Waiting Time = {average_waiting_time:.2f} min | "
    f"Abel Utilization = {abel_utilization:.2f}% | "
    f"Backup Utilization = {backup_utilization:.2f}%"
)