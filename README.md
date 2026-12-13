# Simulation

A group project for our Simulation course. It contains five classic random-digit (Monte Carlo) simulation problems, each built as an interactive **Streamlit** dashboard in Python.

Each model uses the problem's cumulative probability tables to convert random digits into outcomes, either from the digits given in the problem or from freshly generated ones. The results appear as step-by-step simulation tables and Plotly charts.

## Models Included

| File | Problem | What it simulates |
|------|---------|-------------------|
| `M_N_inventory.py` | (M, N) Inventory System | Daily demand and lead time with a 5-day review period over 20 cycles (100 days) |
| `News_dealer_problem.py` | Newspaper Dealer | Daily profit based on good, fair and poor newsdays and the resulting demand |
| `Realibility_simulation.py` | Bearing Reliability | Compares the existing policy (replace on failure) with the proposed policy (replace all three bearings) using cost per 10,000 bearing hours |
| `Single_Server_Queuing_System.py` | Single Server Queue | Interarrival and service times for up to 100 customers |
| `Two_Server_Queuing_System.py` | Two Server Queue | Customer flow across two servers for up to 100 customers |

## Key Features
- Random-digit to outcome mapping using cumulative probability ranges
- Correct handling of 00 / 000 / 0 random digits as the top of each range
- Uses the random digits given in the problem, with an option to extend to more iterations
- Simulation tables and Plotly charts for each model
- A separate dashboard for each problem

## Tech Stack
Python, Streamlit, Pandas, Plotly, Matplotlib

## How to Run
pip install streamlit pandas plotly matplotlib
streamlit run Single_Server_Queuing_System.py

Replace the file name with any other model to run it.

