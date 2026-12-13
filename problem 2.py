import streamlit as st
import pandas as pd

# =========================================================
# PAGE SETUP
# =========================================================

st.set_page_config(
    page_title="Dentist Clinic Simulation",
    page_icon="🦷",
    layout="wide"
)

st.title("🦷 Dentist Clinic Simulation")
st.write("Simulation of the dentist clinic for 4 hours using the given random digits.")

# =========================================================
# INPUT DATA
# =========================================================

categories = [
    "Filling",
    "Crown",
    "Cleaning",
    "Extraction",
    "Checkup"
]

service_times = [
    45,
    60,
    15,
    45,
    15
]

probabilities = [
    0.40,
    0.15,
    0.15,
    0.10,
    0.20
]

cumulative_probabilities = [
    0.40,
    0.55,
    0.70,
    0.80,
    1.00
]

# Random digit ranges (FIXED: Extraction 71-80, Checkup 81-00)
random_ranges = [
    "01-40",
    "41-55",
    "56-70",
    "71-80",
    "81-00"
]

# Given random digits
random_digits = [
    40,
    82,
    11,
    34,
    25,
    66,
    17
]

# =========================================================
# SERVICE DISTRIBUTION TABLE
# =========================================================

st.header("📋 Service Time Distribution")

distribution_df = pd.DataFrame({
    "Category": categories,
    "Time (min)": service_times,
    "Probability": probabilities,
    "Cumulative Probability": cumulative_probabilities,
    "Random Digit Range": random_ranges
})

st.dataframe(
    distribution_df,
    use_container_width=True,
    hide_index=True
)

# =========================================================
# RANDOM DIGITS TABLE
# =========================================================

st.header("🎲 Random Digits")

st.write(
    "Change any random digit below (0 is allowed and is treated as 00 = 100). "
    "The complete simulation will update automatically."
)

random_digit_df = pd.DataFrame({
    "Patient": range(1, 8),
    "Random Digit": random_digits
})

# Editable random digit table
edited_random_digit_df = st.data_editor(
    random_digit_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Patient": st.column_config.NumberColumn(
            "Patient",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # FIXED: was 1, so 0 was rejected
            max_value=100,
            step=1
        )
    },
    key="random_digit_editor"
)

# Take the changed random digits
random_digits = edited_random_digit_df["Random Digit"].tolist()

# =========================================================
# FUNCTION TO DETERMINE SERVICE
# =========================================================

def get_service(random_digit):

    # FIXED: 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 40:
        return "Filling", 45

    elif 41 <= random_digit <= 55:
        return "Crown", 60

    elif 56 <= random_digit <= 70:
        return "Cleaning", 15

    elif 71 <= random_digit <= 80:      # FIXED: was 71-79
        return "Extraction", 45

    elif 81 <= random_digit <= 100:     # FIXED: was 80-100
        return "Checkup", 15

    return "Invalid", 0


# =========================================================
# SIMULATION
# =========================================================

simulation_data = []

previous_service_end = 0

for i, random_digit in enumerate(random_digits):

    # Patients arrive every 30 minutes
    arrival_time = i * 30

    # Determine category and service time
    category, service_time = get_service(random_digit)

    # Service starts when both patient and dentist are available
    service_start = max(
        arrival_time,
        previous_service_end
    )

    # Patient waiting time
    waiting_time = service_start - arrival_time

    # Doctor idle time
    doctor_idle_time = max(
        0,
        arrival_time - previous_service_end
    )

    # Service completion
    service_end = service_start + service_time

    simulation_data.append({
        "Patient": i + 1,
        "Random Digit": random_digit,
        "Arrival Time (min)": arrival_time,
        "Category": category,
        "Service Time (min)": service_time,
        "Service Start (min)": service_start,
        "Service End (min)": service_end,
        "Waiting Time (min)": waiting_time,
        "Doctor Idle Time (min)": doctor_idle_time
    })

    previous_service_end = service_end


simulation_df = pd.DataFrame(simulation_data)

# =========================================================
# CONVERT MINUTES TO CLOCK TIME
# =========================================================

def clock_time(minutes):

    total_minutes = 8 * 60 + minutes

    hour = total_minutes // 60
    minute = total_minutes % 60

    if hour >= 12:
        period = "PM"

        if hour > 12:
            display_hour = hour - 12
        else:
            display_hour = hour

    else:
        period = "AM"
        display_hour = hour

    return f"{display_hour}:{minute:02d} {period}"


display_df = simulation_df.copy()

display_df["Arrival Time"] = display_df["Arrival Time (min)"].apply(
    clock_time
)

display_df["Service Start"] = display_df["Service Start (min)"].apply(
    clock_time
)

display_df["Service End"] = display_df["Service End (min)"].apply(
    clock_time
)

# Select columns for final table
display_df = display_df[
    [
        "Patient",
        "Random Digit",
        "Category",
        "Service Time (min)",
        "Arrival Time",
        "Service Start",
        "Service End",
        "Waiting Time (min)",
        "Doctor Idle Time (min)"
    ]
]

# =========================================================
# SIMULATION RESULTS
# =========================================================

st.header("📊 Simulation Results")

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

total_waiting_time = simulation_df["Waiting Time (min)"].sum()

average_waiting_time = (
    total_waiting_time / len(simulation_df)
)

total_idle_time = simulation_df["Doctor Idle Time (min)"].sum()

average_idle_time = (
    total_idle_time / len(simulation_df)
)

total_service_time = simulation_df["Service Time (min)"].sum()

# =========================================================
# DASHBOARD
# =========================================================

st.header("📈 Simulation Dashboard")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Total Patients",
        len(simulation_df)
    )

with col2:
    st.metric(
        "Total Waiting Time",
        f"{total_waiting_time} min"
    )

with col3:
    st.metric(
        "Average Waiting Time",
        f"{average_waiting_time:.2f} min"
    )

with col4:
    st.metric(
        "Doctor Idle Time",
        f"{total_idle_time} min"
    )

# =========================================================
# FINAL RESULTS TABLE
# =========================================================

st.header("📝 Final Results")

results_df = pd.DataFrame({
    "Particulars": [
        "Number of Patients",
        "Total Waiting Time",
        "Average Waiting Time",
        "Total Doctor Idle Time",
        "Average Doctor Idle Time"
    ],

    "Value": [
        len(simulation_df),
        f"{total_waiting_time} minutes",
        f"{average_waiting_time:.2f} minutes",
        f"{total_idle_time} minutes",
        f"{average_idle_time:.2f} minutes"
    ]
})

st.table(results_df)

# =========================================================
# FINAL ANSWER
# =========================================================

st.success(
    f"Average Waiting Time = {average_waiting_time:.2f} minutes "
    f"| Average Doctor Idle Time = {average_idle_time:.2f} minutes"
)

# =========================================================
# GRAPHS
# =========================================================

st.header("📊 Simulation Graphs")

# ---------------------------------------------------------
# 1. Waiting Time by Patient
# ---------------------------------------------------------

st.subheader("Waiting Time by Patient")

waiting_chart_df = simulation_df[
    ["Patient", "Waiting Time (min)"]
].set_index("Patient")

st.bar_chart(
    waiting_chart_df,
    use_container_width=True
)

# ---------------------------------------------------------
# 2. Service Time by Patient
# ---------------------------------------------------------

st.subheader("Service Time by Patient")

service_chart_df = simulation_df[
    ["Patient", "Service Time (min)"]
].set_index("Patient")

st.bar_chart(
    service_chart_df,
    use_container_width=True
)

# ---------------------------------------------------------
# 3. Doctor Idle Time by Patient
# ---------------------------------------------------------

st.subheader("Doctor Idle Time by Patient")

idle_chart_df = simulation_df[
    ["Patient", "Doctor Idle Time (min)"]
].set_index("Patient")

st.bar_chart(
    idle_chart_df,
    use_container_width=True
)