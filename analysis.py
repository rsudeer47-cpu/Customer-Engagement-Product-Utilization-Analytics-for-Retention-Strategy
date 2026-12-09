from pathlib import Path
import pandas as pd

# Find the CSV inside the data folder
file_path = Path(__file__).parent / "data" / "European_Bank.csv"

# Load the CSV into a table
customers = pd.read_csv(file_path)

# Show basic information about the data
print("The file loaded successfully!")
print("Number of customers and columns:", customers.shape)

print("\nColumn names:")
print(customers.columns.tolist())

print("\nFirst five rows:")
print(customers.head())

print("\nMissing values in each column:")
print(customers.isnull().sum())
print("\nOverall churn rate:")
print(f"{customers['Exited'].mean():.1%}")

print("\nChurn rate by activity (0 = inactive, 1 = active):")
print(customers.groupby("IsActiveMember")["Exited"].mean().round(3))

print("\nChurn rate by number of products:")
print(customers.groupby("NumOfProducts")["Exited"].mean().round(3))
print("\nChurn rate by credit card ownership (0 = no, 1 = yes):")
print(customers.groupby("HasCrCard")["Exited"].mean().round(3))
high_balance_limit = customers["Balance"].quantile(0.75)

at_risk = customers[
    (customers["IsActiveMember"] == 0) &
    (customers["Balance"] >= high_balance_limit)
]

print("\nHigh-balance limit (top 25%):", round(high_balance_limit, 2))
print("Inactive customers with high balances:", len(at_risk))
print("Their churn rate:", f"{at_risk['Exited'].mean():.1%}")
print("\nCustomer count by number of products:")
print(customers["NumOfProducts"].value_counts().sort_index())
import matplotlib.pyplot as plt

churn_by_products = customers.groupby("NumOfProducts")["Exited"].mean()

churn_by_products.plot(kind="bar", color="steelblue")
plt.title("Churn Rate by Number of Products")
plt.xlabel("Number of Products")
plt.ylabel("Churn Rate")
plt.ylim(0, 1)
plt.tight_layout()
plt.savefig("churn_by_products.png")
print("Chart saved as churn_by_products.png")
churn_by_activity = customers.groupby("IsActiveMember")["Exited"].mean()

churn_by_activity.plot(kind="bar", color=["orange", "seagreen"])
plt.title("Churn Rate by Customer Activity")
plt.xlabel("Activity (0 = Inactive, 1 = Active)")
plt.ylabel("Churn Rate")
plt.ylim(0, 1)
plt.tight_layout()
plt.savefig("churn_by_activity.png")
plt.close()

print("Chart saved as churn_by_activity.png")
churn_by_card = customers.groupby("HasCrCard")["Exited"].mean()

churn_by_card.plot(kind="bar", color=["tomato", "steelblue"])
plt.title("Churn Rate by Credit Card Ownership")
plt.xlabel("Credit card (0 = No, 1 = Yes)")
plt.ylabel("Churn Rate")
plt.ylim(0, 1)
plt.tight_layout()
plt.savefig("churn_by_card.png")
plt.close()

print("Chart saved as churn_by_card.png")