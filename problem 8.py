import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Doctor Clinic Simulation",
    page_icon="🩺",
    layout="wide"
)

st.title("🩺 Doctor Clinic Simulation (1 Nurse + 1 Doctor)")

st.write(
    "Simulation of the visit of 5 patients to a clinic. Each patient first "
    "has a checkup with the nurse (fixed service time) and then a full "
    "examination by the doctor (random service time)."
)

# =========================================================
# DISTRIBUTION DATA
# =========================================================

# Time between arrivals (single digit random numbers 1-9, 0)
tba_values = [5, 10, 15]

tba_probabilities = [0.5, 0.3, 0.2]

# Doctor service time (two digit random numbers 01-00)
doctor_service_values = [4, 8, 12]

doctor_service_probabilities = [0.30, 0.55, 0.15]

TBA_SCALE = 10
SERVICE_SCALE = 100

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


tba_cumulative, tba_ranges = build_ranges(
    tba_probabilities,
    TBA_SCALE
)

service_cumulative, service_ranges = build_ranges(
    doctor_service_probabilities,
    SERVICE_SCALE
)

# =========================================================
# TABLE 1 - TIME BETWEEN ARRIVALS
# =========================================================

st.subheader("📊 Table 1 - Time Between Arrivals (TBA)")

tba_df = pd.DataFrame({
    "TBA (min)": tba_values,
    "Probability": tba_probabilities,
    "Cumulative Probability": tba_cumulative,
    "Random Digit Range": [
        range_text(r, 1, TBA_SCALE) for r in tba_ranges
    ]
})

st.dataframe(
    tba_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# TABLE 2 - DOCTOR SERVICE TIME
# =========================================================

st.subheader("📊 Table 2 - Doctor Service Time")

service_df = pd.DataFrame({
    "Doctor Service Time (min)": doctor_service_values,
    "Probability": doctor_service_probabilities,
    "Cumulative Probability": service_cumulative,
    "Random Digit Range": [
        range_text(r, 2, SERVICE_SCALE) for r in service_ranges
    ]
})

st.dataframe(
    service_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# SIMULATION INPUT
# =========================================================

st.subheader("⚙️ Simulation Input")

nurse_service_time = st.number_input(
    "Nurse Service Time (min) - fixed",
    min_value=1,
    value=7,
    step=1
)

# =========================================================
# RANDOM DIGITS
# =========================================================

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit. TBA digits can be from 0 to 10 "
    "(0 is treated as 10) and doctor service digits from 0 to 100 "
    "(0 is treated as 00 = 100). "
    "All calculations will automatically update."
)

# =========================================================
# TBA RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Time Between Arrivals")

default_tba_random_digits = [6, 9, 7, 8]

tba_input_df = pd.DataFrame({
    "Patient": range(2, 6),
    "Random Digit": default_tba_random_digits
})

edited_tba_df = st.data_editor(
    tba_input_df,
    width="stretch",
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Patient": st.column_config.NumberColumn(
            "Patient",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (0 = 10)
            max_value=10,
            step=1
        )
    },
    key="tba_digits"
)

# =========================================================
# DOCTOR SERVICE RANDOM DIGITS
# =========================================================

st.markdown("### Random Digits for Doctor Service Time")

default_service_random_digits = [23, 48, 66, 10, 95]

service_input_df = pd.DataFrame({
    "Patient": range(1, 6),
    "Random Digit": default_service_random_digits
})

edited_service_df = st.data_editor(
    service_input_df,
    width="stretch",
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Patient": st.column_config.NumberColumn(
            "Patient",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # 0 is allowed (00 = 100)
            max_value=100,
            step=1
        )
    },
    key="service_digits"
)

# =========================================================
# VALIDATE RANDOM DIGITS
# =========================================================

if (
    edited_tba_df["Random Digit"].isna().any()
    or
    edited_service_df["Random Digit"].isna().any()
):
    st.error("❌ Please enter a random digit in every cell.")
    st.stop()

tba_random_digits = [
    int(value)
    for value in edited_tba_df["Random Digit"]
]

service_random_digits = [
    int(value)
    for value in edited_service_df["Random Digit"]
]

if any(
    value < 0 or value > TBA_SCALE
    for value in tba_random_digits
):

    st.error(
        "❌ TBA random digits must be between 0 and 10. "
        "Please correct the value."
    )

    st.stop()

if any(
    value < 0 or value > SERVICE_SCALE
    for value in service_random_digits
):

    st.error(
        "❌ Doctor service random digits must be between 0 and 100. "
        "Please correct the value."
    )

    st.stop()

# =========================================================
# CALCULATE ARRIVAL TIMES
# =========================================================

number_of_patients = 5

arrival_times = [0]
time_between_arrivals = [0]

for random_digit in tba_random_digits:

    tba = find_value(
        random_digit,
        tba_values,
        tba_ranges,
        TBA_SCALE
    )

    time_between_arrivals.append(tba)

    arrival_times.append(arrival_times[-1] + tba)

# =========================================================
# SIMULATION
# =========================================================

nurse_free_at = 0

doctor_free_at = 0

simulation_results = []

for i in range(number_of_patients):

    patient = i + 1

    arrival_time = arrival_times[i]

    # -----------------------------------------------------
    # RANDOM DIGIT FOR TBA
    # -----------------------------------------------------

    if i == 0:
        tba_rd = "-"
    else:
        tba_rd = f"{tba_random_digits[i - 1] % TBA_SCALE}"

    # -----------------------------------------------------
    # NURSE CHECKUP
    # -----------------------------------------------------

    nurse_start = max(arrival_time, nurse_free_at)

    nurse_waiting_time = nurse_start - arrival_time

    nurse_end = nurse_start + nurse_service_time

    nurse_free_at = nurse_end

    # -----------------------------------------------------
    # DOCTOR SERVICE TIME
    # -----------------------------------------------------

    service_rd = service_random_digits[i]

    doctor_service_time = find_value(
        service_rd,
        doctor_service_values,
        service_ranges,
        SERVICE_SCALE
    )

    # -----------------------------------------------------
    # DOCTOR EXAMINATION
    # -----------------------------------------------------

    doctor_start = max(nurse_end, doctor_free_at)

    doctor_waiting_time = doctor_start - nurse_end

    doctor_idle_time = max(0, nurse_end - doctor_free_at)

    doctor_end = doctor_start + doctor_service_time

    doctor_free_at = doctor_end

    # -----------------------------------------------------
    # TIME SPENT IN THE CLINIC
    # -----------------------------------------------------

    time_in_clinic = doctor_end - arrival_time

    simulation_results.append({
        "Patient": patient,
        "RD for TBA": tba_rd,
        "TBA": time_between_arrivals[i],
        "Arrival Time": arrival_time,
        "Nurse Waiting Time": nurse_waiting_time,
        "Nurse Start": nurse_start,
        "Nurse End": nurse_end,
        "Doctor Waiting Time": doctor_waiting_time,
        "Doctor Start": doctor_start,
        "RD for Doctor ST": f"{service_rd % SERVICE_SCALE:02d}",
        "Doctor Service Time": doctor_service_time,
        "Doctor End": doctor_end,
        "Time Spent in Clinic": time_in_clinic,
        "Doctor Idle Time": doctor_idle_time
    })

simulation_df = pd.DataFrame(simulation_results)

# =========================================================
# SOLUTION TABLE
# =========================================================

st.subheader("📋 Simulation Solution Table")

st.write(
    "Time Spent in Clinic = Doctor End − Arrival Time | "
    "Doctor Idle Time = Nurse End − Previous Doctor End (when positive)"
)

# The first patient has no time between arrivals
display_df = simulation_df.copy()

display_df["TBA"] = display_df["TBA"].astype(str)

display_df.loc[0, "TBA"] = "-"

st.dataframe(
    display_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# CALCULATIONS
# =========================================================

total_time_in_clinic = simulation_df["Time Spent in Clinic"].sum()

average_time_in_clinic = total_time_in_clinic / number_of_patients

total_doctor_idle_time = simulation_df["Doctor Idle Time"].sum()

total_simulation_time = simulation_df["Doctor End"].max()

doctor_busy_time = simulation_df["Doctor Service Time"].sum()

doctor_utilization = (doctor_busy_time / total_simulation_time) * 100

doctor_idle_percentage = (
    total_doctor_idle_time / total_simulation_time
) * 100

nurse_busy_time = number_of_patients * nurse_service_time

nurse_utilization = (nurse_busy_time / total_simulation_time) * 100

average_nurse_waiting = simulation_df["Nurse Waiting Time"].mean()

average_doctor_waiting = simulation_df["Doctor Waiting Time"].mean()

maximum_time_in_clinic = simulation_df["Time Spent in Clinic"].max()

# =========================================================
# EVENT LIST (TIME ADVANCE)
# =========================================================

# Event priority at the same clock time
event_priority = {
    "Doctor Service End (Departure)": 0,
    "Nurse Service End": 1,
    "Arrival": 2,
    "Nurse Service Start": 3,
    "Doctor Service Start": 4
}

events = []

for index, row in simulation_df.iterrows():

    patient = row["Patient"]

    events.append((row["Arrival Time"], "Arrival", patient))
    events.append((row["Nurse Start"], "Nurse Service Start", patient))
    events.append((row["Nurse End"], "Nurse Service End", patient))
    events.append((row["Doctor Start"], "Doctor Service Start", patient))
    events.append((row["Doctor End"], "Doctor Service End (Departure)", patient))

events.sort(
    key=lambda event: (event[0], event_priority[event[1]], event[2])
)

nurse_queue = 0
nurse_busy = False
doctor_queue = 0
doctor_busy = False

event_rows = []

for clock, event_type, patient in events:

    if event_type == "Arrival":
        nurse_queue += 1

    elif event_type == "Nurse Service Start":
        nurse_queue -= 1
        nurse_busy = True

    elif event_type == "Nurse Service End":
        nurse_busy = False
        doctor_queue += 1

    elif event_type == "Doctor Service Start":
        doctor_queue -= 1
        doctor_busy = True

    else:
        doctor_busy = False

    event_rows.append({
        "Clock Time": clock,
        "Event": event_type,
        "Patient": patient,
        "Waiting for Nurse": nurse_queue,
        "Nurse Status": "Busy" if nurse_busy else "Idle",
        "Waiting for Doctor": doctor_queue,
        "Doctor Status": "Busy" if doctor_busy else "Idle"
    })

event_df = pd.DataFrame(event_rows)

# =========================================================
# DASHBOARD
# =========================================================

st.subheader("📈 Dashboard")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Time Spent in Clinic",
        f"{total_time_in_clinic} min"
    )

with col2:
    st.metric(
        "Average Time in Clinic",
        f"{average_time_in_clinic:.2f} min"
    )

with col3:
    st.metric(
        "Total Doctor Idle Time",
        f"{total_doctor_idle_time} min"
    )

col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Total Simulation Time",
        f"{total_simulation_time} min"
    )

with col5:
    st.metric(
        "Doctor Utilization",
        f"{doctor_utilization:.2f}%"
    )

with col6:
    st.metric(
        "Nurse Utilization",
        f"{nurse_utilization:.2f}%"
    )

col7, col8, col9 = st.columns(3)

with col7:
    st.metric(
        "Average Waiting for Nurse",
        f"{average_nurse_waiting:.2f} min"
    )

with col8:
    st.metric(
        "Average Waiting for Doctor",
        f"{average_doctor_waiting:.2f} min"
    )

with col9:
    st.metric(
        "Maximum Time in Clinic",
        f"{maximum_time_in_clinic} min"
    )

# =========================================================
# EVENT LIST TABLE
# =========================================================

st.subheader("🕒 Event List (Time Advance)")

st.write(
    "The simulation clock moves from one event to the next event "
    "in time order."
)

st.dataframe(
    event_df,
    width="stretch",
    hide_index=True
)

# =========================================================
# GRAPH 1 - TIME SPENT IN CLINIC
# =========================================================

st.subheader("⏳ Time Spent in Clinic by Patient")

fig1 = px.bar(
    simulation_df,
    x="Patient",
    y="Time Spent in Clinic",
    text="Time Spent in Clinic",
    title="Time Spent in Clinic by Each Patient"
)

fig1.update_traces(
    textposition="outside"
)

fig1.update_layout(
    xaxis_title="Patient",
    yaxis_title="Time (minutes)",
    xaxis=dict(dtick=1)
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# =========================================================
# GRAPH 2 - DOCTOR SERVICE TIME
# =========================================================

st.subheader("⏱️ Doctor Service Time by Patient")

fig2 = px.bar(
    simulation_df,
    x="Patient",
    y="Doctor Service Time",
    text="Doctor Service Time",
    title="Doctor Service Time for Each Patient"
)

fig2.update_traces(
    textposition="outside"
)

fig2.update_layout(
    xaxis_title="Patient",
    yaxis_title="Service Time (minutes)",
    xaxis=dict(dtick=1)
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# =========================================================
# GRAPH 3 - NURSE AND DOCTOR TIMELINE
# =========================================================

st.subheader("📅 Nurse and Doctor Timeline")

fig3 = go.Figure()

fig3.add_trace(go.Bar(
    y=simulation_df["Patient"],
    x=[nurse_service_time] * number_of_patients,
    base=simulation_df["Nurse Start"],
    orientation="h",
    name="Nurse Checkup"
))

fig3.add_trace(go.Bar(
    y=simulation_df["Patient"],
    x=simulation_df["Doctor Service Time"],
    base=simulation_df["Doctor Start"],
    orientation="h",
    name="Doctor Examination"
))

fig3.add_trace(go.Scatter(
    y=simulation_df["Patient"],
    x=simulation_df["Arrival Time"],
    mode="markers",
    name="Arrival",
    marker=dict(symbol="diamond", size=10)
))

fig3.update_layout(
    title="Nurse Checkup and Doctor Examination of Each Patient",
    xaxis_title="Time (minutes)",
    yaxis_title="Patient",
    barmode="overlay",
    yaxis=dict(autorange="reversed", dtick=1)
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# =========================================================
# GRAPH 4 - DOCTOR BUSY VS IDLE
# =========================================================

st.subheader("🧑‍⚕️ Doctor Busy vs Idle Time")

utilization_df = pd.DataFrame({
    "Status": ["Busy", "Idle"],
    "Time (min)": [doctor_busy_time, total_doctor_idle_time]
})

fig4 = px.pie(
    utilization_df,
    names="Status",
    values="Time (min)",
    title="Doctor Utilization"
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
    f"**Average Time a Patient Spends in the Clinic = "
    f"{total_time_in_clinic} / {number_of_patients} = "
    f"{average_time_in_clinic:.2f} minutes**"
)

st.write(
    f"**Total Idle Time of Doctor = {total_doctor_idle_time} minutes**"
)

st.write(
    f"**Total Simulation Time = {total_simulation_time} minutes**"
)

st.write(
    f"**Doctor Busy Time = {doctor_busy_time} minutes**"
)

st.write(
    f"**Doctor Utilization = "
    f"({doctor_busy_time} / {total_simulation_time}) × 100 = "
    f"{doctor_utilization:.2f}%**"
)

st.write(
    f"**Doctor Idle Percentage = {doctor_idle_percentage:.2f}%**"
)

st.write(
    f"**Nurse Utilization = "
    f"({nurse_busy_time} / {total_simulation_time}) × 100 = "
    f"{nurse_utilization:.2f}%**"
)

# =========================================================
# FINAL ANSWER BOX
# =========================================================

st.success(
    f"Average Time in Clinic = {average_time_in_clinic:.2f} min | "
    f"Total Doctor Idle Time = {total_doctor_idle_time} min"
)