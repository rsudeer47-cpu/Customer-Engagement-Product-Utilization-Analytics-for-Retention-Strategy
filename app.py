from pathlib import Path
import pandas as pd
import streamlit as st

file_path = Path(__file__).parent / "data" / "European_Bank.csv"
customers = pd.read_csv(file_path)

st.title("Customer Retention Dashboard")
st.write("Explore customer activity, product use, and churn.")
summary_path = Path(__file__).parent / "executive_summary.md"

if summary_path.exists():
    st.subheader("Executive Summary")
    st.markdown(summary_path.read_text(encoding="utf-8"))

# Filters
st.sidebar.header("Customer filters")

activity = st.sidebar.selectbox(
    "Activity",
    ["All", "Active", "Inactive"]
)

product = st.sidebar.selectbox(
    "Number of products",
    ["All", 1, 2, 3, 4]
)

min_balance = float(customers["Balance"].min())
max_balance = float(customers["Balance"].max())
balance_range = st.sidebar.slider(
    "Balance range",
    min_value=min_balance,
    max_value=max_balance,
    value=(min_balance, max_balance)
)

min_salary = float(customers["EstimatedSalary"].min())
max_salary = float(customers["EstimatedSalary"].max())
salary_range = st.sidebar.slider(
    "Estimated salary range",
    min_value=min_salary,
    max_value=max_salary,
    value=(min_salary, max_salary)
)

# Apply filters
filtered = customers.copy()

if activity == "Active":
    filtered = filtered[filtered["IsActiveMember"] == 1]
elif activity == "Inactive":
    filtered = filtered[filtered["IsActiveMember"] == 0]

if product != "All":
    filtered = filtered[filtered["NumOfProducts"] == product]

filtered = filtered[
    filtered["Balance"].between(balance_range[0], balance_range[1])
]
filtered = filtered[
    filtered["EstimatedSalary"].between(salary_range[0], salary_range[1])
]

# Show results
st.metric("Customers matching filters", len(filtered))

if len(filtered) > 0:
    st.metric("Churn rate for matching customers", f"{filtered['Exited'].mean():.1%}")

    st.subheader("Churn rate by activity")
    st.bar_chart(filtered.groupby("IsActiveMember")["Exited"].mean())

    st.subheader("Churn rate by number of products")
    st.bar_chart(filtered.groupby("NumOfProducts")["Exited"].mean())

    st.subheader("Matching customers")
    st.dataframe(
        filtered.drop(columns=["CustomerId", "Surname"]).head(100)
    )
else:
    st.info("No customers match these filters. Try changing them.")
    st.subheader("High-balance inactive customers")

high_balance_limit = customers["Balance"].quantile(0.75)

at_risk = customers[
    (customers["IsActiveMember"] == 0) &
    (customers["Balance"] >= high_balance_limit)
]

st.write(f"High-balance threshold (top 25%): {high_balance_limit:,.2f}")
st.metric("Inactive customers with high balances", len(at_risk))

if len(at_risk) > 0:
    st.metric("Churn rate in this group", f"{at_risk['Exited'].mean():.1%}")