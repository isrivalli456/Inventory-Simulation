import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------------
st.set_page_config(
    page_title="Bakery Cake Demand Simulation",
    page_icon="🍰",
    layout="wide"
)

st.title("🍰 Bakery Cake Demand Simulation")
st.write("Simulation of cake demand for the next 10 days using random digits.")

# ---------------------------------------------------------
# DEMAND DISTRIBUTION
# ---------------------------------------------------------
distribution = pd.DataFrame({
    "Demand": [0, 15, 25, 35, 45, 50],
    "Probability": [0.01, 0.15, 0.20, 0.50, 0.12, 0.02],
    "Cumulative Probability": [0.01, 0.16, 0.36, 0.86, 0.98, 1.00],
    "Random Digit": ["01", "02-16", "17-36", "37-86", "87-98", "99-00"]
})

st.subheader("📊 Demand Probability Distribution")
st.dataframe(
    distribution,
    width="stretch",
    hide_index=True
)

# ---------------------------------------------------------
# INPUTS
# ---------------------------------------------------------
st.subheader("⚙️ Simulation Inputs")

col1, col2 = st.columns(2)

with col1:
    daily_production = st.number_input(
        "Daily Production of Cakes",
        min_value=1,
        value=35,
        step=1
    )

with col2:
    initial_stock = st.number_input(
        "Initial Stock",
        min_value=0,
        value=0,
        step=1
    )

# ---------------------------------------------------------
# RANDOM DIGITS
# ---------------------------------------------------------
default_random_digits = [48, 78, 9, 51, 56, 77, 15, 14, 68, 9]

st.subheader("🎲 Random Digits")

st.write(
    "Change any random digit below (0 is allowed and is treated "
    "as 00 = 100)."
)

random_df = pd.DataFrame({
    "Day": list(range(1, 11)),
    "Random Digit": default_random_digits
})

edited_df = st.data_editor(
    random_df,
    width="stretch",
    hide_index=True,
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
    },
    key="random_digit_editor"
)

# ---------------------------------------------------------
# VALIDATE RANDOM DIGITS
# ---------------------------------------------------------
random_digits = edited_df["Random Digit"].tolist()

if any(pd.isna(x) for x in random_digits):
    st.error("❌ Please enter a random digit for every day.")
    st.stop()

random_digits = [int(x) for x in random_digits]

# FIXED: validation now allows 0 (was x < 1)
if any(x < 0 or x > 100 for x in random_digits):
    st.error("❌ Random digits must be between 0 and 100.")
    st.stop()

# ---------------------------------------------------------
# FUNCTION TO FIND DEMAND
# ---------------------------------------------------------
def get_demand(random_digit):

    # FIXED: 00 is treated as 100 in random digit tables
    if random_digit == 0:
        random_digit = 100

    if random_digit == 1:
        return 0
    elif 2 <= random_digit <= 16:
        return 15
    elif 17 <= random_digit <= 36:
        return 25
    elif 37 <= random_digit <= 86:
        return 35
    elif 87 <= random_digit <= 98:
        return 45
    elif 99 <= random_digit <= 100:
        return 50

    return 0


# ---------------------------------------------------------
# SIMULATION
# ---------------------------------------------------------
simulation_data = []

previous_stock = initial_stock

for day in range(1, 11):

    random_digit = random_digits[day - 1]

    demand = get_demand(random_digit)

    stock = previous_stock + daily_production - demand

    simulation_data.append({
        "Date": day,
        "Random Digit for Demand": f"{random_digit:02d}",
        "Demand": demand,
        "Stock": stock
    })

    previous_stock = stock

# ---------------------------------------------------------
# SOLUTION TABLE
# ---------------------------------------------------------
solution_df = pd.DataFrame(simulation_data)

st.subheader("📋 Simulation Solution")

st.dataframe(
    solution_df,
    width="stretch",
    hide_index=True
)

# ---------------------------------------------------------
# CALCULATIONS
# ---------------------------------------------------------
total_production = daily_production * 10
total_demand = solution_df["Demand"].sum()
final_stock = solution_df["Stock"].iloc[-1]
average_demand = total_demand / 10

# ---------------------------------------------------------
# DASHBOARD
# ---------------------------------------------------------
st.subheader("📈 Simulation Results")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Daily Production",
        f"{daily_production} cakes"
    )

with col2:
    st.metric(
        "Total Production",
        f"{total_production} cakes"
    )

with col3:
    st.metric(
        "Average Demand",
        f"{average_demand:.2f} cakes/day"
    )

with col4:
    st.metric(
        "Final Stock",
        f"{final_stock} cakes"
    )

# ---------------------------------------------------------
# ADDITIONAL INFORMATION
# ---------------------------------------------------------
st.subheader("📌 Final Calculations")

st.write(f"**Total Production for 10 Days:** {total_production} cakes")
st.write(f"**Total Demand for 10 Days:** {total_demand} cakes")
st.write(f"**Average Daily Demand:** {average_demand:.2f} cakes")
st.write(f"**Final Stock after 10 Days:** {final_stock} cakes")

# ---------------------------------------------------------
# GRAPH 1 - DAILY DEMAND
# ---------------------------------------------------------
st.subheader("📊 Daily Demand")

fig1 = px.bar(
    solution_df,
    x="Date",
    y="Demand",
    text="Demand",
    title="Daily Cake Demand"
)

fig1.update_traces(
    textposition="outside"
)

fig1.update_layout(
    xaxis_title="Day",
    yaxis_title="Demand (Cakes)"
)

st.plotly_chart(
    fig1,
    width="stretch"
)

# ---------------------------------------------------------
# GRAPH 2 - STOCK LEVEL
# ---------------------------------------------------------
st.subheader("📦 Stock Level")

fig2 = px.line(
    solution_df,
    x="Date",
    y="Stock",
    markers=True,
    text="Stock",
    title="Stock Level Over 10 Days"
)

fig2.update_traces(
    textposition="top center"
)

fig2.update_layout(
    xaxis_title="Day",
    yaxis_title="Stock (Cakes)"
)

st.plotly_chart(
    fig2,
    width="stretch"
)

# ---------------------------------------------------------
# GRAPH 3 - PRODUCTION VS DEMAND
# ---------------------------------------------------------
st.subheader("📈 Production vs Demand")

comparison_df = pd.DataFrame({
    "Day": list(range(1, 11)),
    "Production": [daily_production] * 10,
    "Demand": solution_df["Demand"]
})

fig3 = px.line(
    comparison_df,
    x="Day",
    y=["Production", "Demand"],
    markers=True,
    title="Daily Production vs Daily Demand"
)

fig3.update_layout(
    xaxis_title="Day",
    yaxis_title="Cakes"
)

st.plotly_chart(
    fig3,
    width="stretch"
)

# ---------------------------------------------------------
# CONCLUSION
# ---------------------------------------------------------
st.subheader("✅ Conclusion")

st.write(
    f"The bakery produces {daily_production} cakes per day. "
    f"During the 10-day simulation, the total demand is {total_demand} cakes "
    f"and the average daily demand is {average_demand:.2f} cakes. "
    f"The final stock after 10 days is {final_stock} cakes."
)