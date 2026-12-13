import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Mobile Production Simulation",
    page_icon="📱",
    layout="wide"
)

# ---------------------------------------------------------
# TITLE
# ---------------------------------------------------------
st.title("📱 Mobile Production Simulation")
st.write(
    "Simulation of daily mobile production and truck capacity "
    "using the Monte Carlo method."
)

# ---------------------------------------------------------
# PROBABILITY DISTRIBUTION
# ---------------------------------------------------------
production_values = [
    196, 197, 198, 199, 200,
    201, 202, 203, 204
]

probabilities = [
    0.05, 0.09, 0.12, 0.14, 0.20,
    0.15, 0.11, 0.08, 0.06
]

cumulative_probabilities = [
    0.05, 0.14, 0.26, 0.40, 0.60,
    0.75, 0.86, 0.94, 1.00
]

random_ranges = [
    "01-05",
    "06-14",
    "15-26",
    "27-40",
    "41-60",
    "61-75",
    "76-86",
    "87-94",
    "95-00"
]

# ---------------------------------------------------------
# DISTRIBUTION TABLE
# ---------------------------------------------------------
distribution_df = pd.DataFrame({
    "Daily Production": production_values,
    "Probability": probabilities,
    "Cumulative Probability": cumulative_probabilities,
    "Random Digit Range": random_ranges
})

st.subheader("📊 Probability Distribution")

st.dataframe(
    distribution_df,
    use_container_width=True,
    hide_index=True
)

# ---------------------------------------------------------
# RANDOM DIGITS
# ---------------------------------------------------------
default_random_digits = [
    82, 89, 78, 24, 53,
    61, 18, 45, 4, 23,
    50, 77, 27, 54, 10
]

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit below (0 is allowed and is treated "
    "as 00 = 100). The complete simulation will automatically recalculate."
)

random_digit_df = pd.DataFrame({
    "Day": range(1, len(default_random_digits) + 1),
    "Random Digit": default_random_digits
})

edited_random_digit_df = st.data_editor(
    random_digit_df,
    use_container_width=True,
    hide_index=True,
    num_rows="fixed",
    column_config={
        "Day": st.column_config.NumberColumn(
            "Day",
            disabled=True
        ),
        "Random Digit": st.column_config.NumberColumn(
            "Random Digit",
            min_value=0,      # FIXED: was 1, so 0 was rejected
            max_value=100,
            step=1
        )
    }
)

# ---------------------------------------------------------
# FUNCTION TO FIND PRODUCTION
# ---------------------------------------------------------
def get_production(random_digit):

    # FIXED: 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if 1 <= random_digit <= 5:
        return 196

    elif 6 <= random_digit <= 14:
        return 197

    elif 15 <= random_digit <= 26:
        return 198

    elif 27 <= random_digit <= 40:
        return 199

    elif 41 <= random_digit <= 60:
        return 200

    elif 61 <= random_digit <= 75:
        return 201

    elif 76 <= random_digit <= 86:
        return 202

    elif 87 <= random_digit <= 94:
        return 203

    elif 95 <= random_digit <= 100:
        return 204

    else:
        return None


# ---------------------------------------------------------
# SIMULATION
# ---------------------------------------------------------
truck_capacity = 200

simulation_results = []

previous_waiting = 0

for index, row in edited_random_digit_df.iterrows():

    day = int(row["Day"])
    random_digit = int(row["Random Digit"])

    production = get_production(random_digit)

    # Total mobiles available including previous waiting mobiles
    total_available = previous_waiting + production

    # Mobiles loaded into truck
    mobiles_loaded = min(total_available, truck_capacity)

    # Mobiles remaining in factory
    mobiles_waiting = max(
        0,
        total_available - truck_capacity
    )

    # Empty space in truck
    empty_spaces = max(
        0,
        truck_capacity - total_available
    )

    simulation_results.append({
        "Day": day,
        "Random Digit": f"{random_digit:02d}",
        "Production": production,
        "Mobiles Waiting": mobiles_waiting,
        "Empty Spaces": empty_spaces,
        "Mobiles Loaded": mobiles_loaded
    })

    # Carry remaining mobiles to next day
    previous_waiting = mobiles_waiting


# ---------------------------------------------------------
# SIMULATION DATAFRAME
# ---------------------------------------------------------
simulation_df = pd.DataFrame(simulation_results)

# ---------------------------------------------------------
# SOLUTION TABLE
# ---------------------------------------------------------
st.subheader("📋 Simulation Solution Table")

solution_df = simulation_df[
    [
        "Day",
        "Random Digit",
        "Production",
        "Mobiles Waiting",
        "Empty Spaces"
    ]
].copy()

solution_df.columns = [
    "Day",
    "Random Digit",
    "Production",
    "No. of Mobiles Waiting",
    "Empty Space in Truck"
]

st.dataframe(
    solution_df,
    use_container_width=True,
    hide_index=True
)

# ---------------------------------------------------------
# DASHBOARD METRICS
# ---------------------------------------------------------
st.subheader("📈 Dashboard")

total_days = len(simulation_df)

total_production = simulation_df["Production"].sum()

total_waiting = simulation_df["Mobiles Waiting"].sum()

average_waiting = simulation_df["Mobiles Waiting"].mean()

total_empty_spaces = simulation_df["Empty Spaces"].sum()

average_empty_spaces = simulation_df["Empty Spaces"].mean()

total_loaded = simulation_df["Mobiles Loaded"].sum()


col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Days",
        total_days
    )

with col2:
    st.metric(
        "Total Production",
        total_production
    )

with col3:
    st.metric(
        "Total Mobiles Loaded",
        total_loaded
    )


col4, col5, col6 = st.columns(3)

with col4:
    st.metric(
        "Total Mobiles Waiting",
        total_waiting
    )

with col5:
    st.metric(
        "Average Mobiles Waiting",
        f"{average_waiting:.2f}"
    )

with col6:
    st.metric(
        "Average Empty Spaces",
        f"{average_empty_spaces:.2f}"
    )

# ---------------------------------------------------------
# GRAPH 1 - DAILY MOBILE PRODUCTION
# ---------------------------------------------------------
st.subheader("📊 Daily Mobile Production")

fig1, ax1 = plt.subplots()

ax1.plot(
    simulation_df["Day"],
    simulation_df["Production"],
    marker="o"
)

ax1.set_xlabel("Day")
ax1.set_ylabel("Number of Mobiles")
ax1.set_title("Daily Mobile Production")

ax1.set_xticks(simulation_df["Day"])

ax1.grid(True)

st.pyplot(fig1)

# ---------------------------------------------------------
# GRAPH 2 - MOBILES WAITING
# ---------------------------------------------------------
st.subheader("📦 Mobiles Waiting in Factory")

fig2, ax2 = plt.subplots()

ax2.bar(
    simulation_df["Day"],
    simulation_df["Mobiles Waiting"]
)

ax2.set_xlabel("Day")
ax2.set_ylabel("Number of Mobiles")
ax2.set_title("Mobiles Waiting in Factory")

ax2.set_xticks(simulation_df["Day"])

st.pyplot(fig2)

# ---------------------------------------------------------
# GRAPH 3 - EMPTY SPACE IN TRUCK
# ---------------------------------------------------------
st.subheader("🚚 Empty Space in Truck")

fig3, ax3 = plt.subplots()

ax3.bar(
    simulation_df["Day"],
    simulation_df["Empty Spaces"]
)

ax3.set_xlabel("Day")
ax3.set_ylabel("Empty Spaces")
ax3.set_title("Empty Spaces in Truck")

ax3.set_xticks(simulation_df["Day"])

st.pyplot(fig3)

# ---------------------------------------------------------
# FINAL RESULTS
# ---------------------------------------------------------
st.subheader("✅ Final Results")

st.write(
    f"**Number of Days:** {total_days}"
)

st.write(
    f"**Total Production:** {total_production} mobiles"
)

st.write(
    f"**Total Mobiles Waiting:** {total_waiting} mobiles"
)

st.write(
    f"**Average Mobiles Waiting in Factory:** "
    f"{average_waiting:.2f} mobiles"
)

st.write(
    f"**Total Empty Spaces in Truck:** "
    f"{total_empty_spaces}"
)

st.write(
    f"**Average Empty Spaces in Truck:** "
    f"{average_empty_spaces:.2f}"
)

# ---------------------------------------------------------
# FINAL ANSWER BOX
# ---------------------------------------------------------
st.success(
    f"Average Mobiles Waiting in Factory = "
    f"{average_waiting:.2f} mobiles  |  "
    f"Average Empty Spaces in Truck = "
    f"{average_empty_spaces:.2f}"
)