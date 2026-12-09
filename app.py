from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="Customer Retention Dashboard", layout="wide")

PROJECT_DIR = Path(__file__).parent
DATA_PATH = PROJECT_DIR / "data" / "European_Bank.csv"
SUMMARY_PATH = PROJECT_DIR / "executive_summary.md"

customers = pd.read_csv(DATA_PATH)

st.title("Customer Retention Dashboard")
st.write(
    "Use the filters to explore which customer groups have higher or lower churn. "
    "Churn means the customer left the bank."
)

with st.expander("How to use this dashboard", expanded=True):
    st.markdown(
        """
        1. Choose customer activity and product count in the sidebar.
        2. Narrow the group by balance or estimated salary.
        3. Read each chart together with its customer count. Small groups can have less stable rates.

        **A churn rate is the percentage of customers in a group whose `Exited` value is 1.**
        The charts describe patterns in this dataset; they do not prove what caused a customer to leave.
        """
    )

st.sidebar.header("Choose which customers to view")

activity_choice = st.sidebar.selectbox(
    "Activity status",
    ["All customers", "Active", "Inactive"],
    help="Active means IsActiveMember = 1. Inactive means IsActiveMember = 0.",
)

product_options = ["All product counts"] + sorted(customers["NumOfProducts"].dropna().unique().tolist())
product_choice = st.sidebar.selectbox(
    "Number of products",
    product_options,
    help="Choose how many bank products a customer has.",
)

balance_min = float(customers["Balance"].min())
balance_max = float(customers["Balance"].max())
balance_range = st.sidebar.slider(
    "Account balance range",
    min_value=balance_min,
    max_value=balance_max,
    value=(balance_min, balance_max),
    step=1000.0,
    format="$%.0f",
)

salary_min = float(customers["EstimatedSalary"].min())
salary_max = float(customers["EstimatedSalary"].max())
salary_range = st.sidebar.slider(
    "Estimated salary range",
    min_value=salary_min,
    max_value=salary_max,
    value=(salary_min, salary_max),
    step=5000.0,
    format="$%.0f",
)

filtered = customers.copy()

if activity_choice == "Active":
    filtered = filtered[filtered["IsActiveMember"] == 1]
elif activity_choice == "Inactive":
    filtered = filtered[filtered["IsActiveMember"] == 0]

if product_choice != "All product counts":
    filtered = filtered[filtered["NumOfProducts"] == product_choice]

filtered = filtered[filtered["Balance"].between(balance_range[0], balance_range[1])]
filtered = filtered[filtered["EstimatedSalary"].between(salary_range[0], salary_range[1])]

st.header("Your selected customer group")

if filtered.empty:
    st.info("No customers match these filters. Try widening one or more ranges.")
else:
    exited_count = int(filtered["Exited"].sum())
    churn_rate = filtered["Exited"].mean()

    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Customers in this view", f"{len(filtered):,}")
    metric_b.metric("Customers who left", f"{exited_count:,}")
    metric_c.metric("Churn rate in this view", f"{churn_rate:.1%}")
    st.caption("These totals update when you change the sidebar filters.")

    chart_left, chart_right = st.columns(2)

    with chart_left:
        st.subheader("Churn by activity")
        st.caption("Compare the percentage who left in each activity group.")
        activity_summary = (
            filtered.groupby("IsActiveMember")
            .agg(Customers=("Exited", "size"), Churn=("Exited", "mean"))
            .reset_index()
        )
        activity_summary["Activity"] = activity_summary["IsActiveMember"].map(
            {0: "Inactive", 1: "Active"}
        )
        activity_summary["Churn rate (%)"] = activity_summary["Churn"] * 100
        st.bar_chart(
            activity_summary.set_index("Activity")["Churn rate (%)"],
            color="#147D83",
        )
        st.dataframe(
            activity_summary[["Activity", "Customers", "Churn rate (%)"]].style.format(
                {"Churn rate (%)": "{:.1f}%"}
            ),
            hide_index=True,
            use_container_width=True,
        )

    with chart_right:
        st.subheader("Churn by number of products")
        st.caption("Customer counts are shown below each rate so small groups are clear.")
        product_summary = (
            filtered.groupby("NumOfProducts")
            .agg(Customers=("Exited", "size"), Churn=("Exited", "mean"))
            .reset_index()
        )
        product_summary["Product group"] = product_summary["NumOfProducts"].map(
            lambda count: f"{int(count)} product" + ("s" if count != 1 else "")
        )
        product_summary["Churn rate (%)"] = product_summary["Churn"] * 100
        st.bar_chart(
            product_summary.set_index("Product group")["Churn rate (%)"],
            color="#447FA8",
        )
        st.dataframe(
            product_summary[["Product group", "Customers", "Churn rate (%)"]].style.format(
                {"Churn rate (%)": "{:.1f}%"}
            ),
            hide_index=True,
            use_container_width=True,
        )

    st.subheader("Churn by credit card ownership")
    st.caption("This comparison shows whether churn differs between cardholders and non-cardholders.")
    card_summary = (
        filtered.groupby("HasCrCard")
        .agg(Customers=("Exited", "size"), Churn=("Exited", "mean"))
        .reset_index()
    )
    card_summary["Credit card"] = card_summary["HasCrCard"].map(
        {0: "No credit card", 1: "Has credit card"}
    )
    card_summary["Churn rate (%)"] = card_summary["Churn"] * 100
    st.bar_chart(
        card_summary.set_index("Credit card")["Churn rate (%)"],
        color="#D99A32",
    )
    st.dataframe(
        card_summary[["Credit card", "Customers", "Churn rate (%)"]].style.format(
            {"Churn rate (%)": "{:.1f}%"}
        ),
        hide_index=True,
        use_container_width=True,
    )

st.header("Group to investigate: inactive customers with high balances")
high_balance_limit = customers["Balance"].quantile(0.75)
at_risk = customers[
    (customers["IsActiveMember"] == 0)
    & (customers["Balance"] >= high_balance_limit)
]

risk_a, risk_b = st.columns(2)
risk_a.metric("High-balance cutoff (top 25%)", f"${high_balance_limit:,.0f}")
risk_b.metric("Inactive customers above cutoff", f"{len(at_risk):,}")
if not at_risk.empty:
    st.write(f"Churn rate in this group: **{at_risk['Exited'].mean():.1%}**")
    st.caption(
        "This group had higher churn in the supplied data. It is a group for further review, "
        "not proof that balance or inactivity caused customers to leave."
    )

with st.expander("View matching customer records"):
    show_identifiers = st.checkbox(
        "Show customer ID and surname",
        value=False
    )

    if not filtered.empty:
        if show_identifiers:
            st.warning("This table includes identifying customer details.")
            columns = [
                "CustomerId", "Surname", "Age", "Geography", "Balance",
                "NumOfProducts", "IsActiveMember", "Exited"
            ]
            st.dataframe(
                filtered[columns].head(100),
                hide_index=True,
                use_container_width=True
            )
        else:
            st.caption("Names and customer IDs are hidden.")
            safe_columns = filtered.drop(
                columns=["CustomerId", "Surname"],
                errors="ignore"
            )
            st.dataframe(
                safe_columns.head(100),
                hide_index=True,
                use_container_width=True
            )
    else:
        st.write("There are no rows to show for the current filters.")

if SUMMARY_PATH.exists():
    with st.expander("Read the executive summary"):
        st.markdown(SUMMARY_PATH.read_text(encoding="utf-8"))
