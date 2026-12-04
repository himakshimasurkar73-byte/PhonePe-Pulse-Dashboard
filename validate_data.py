import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent / "cleaned_data"

# Load the prepared datasets.
agg_txn = pd.read_csv(BASE_DIR / "aggregated_transaction.csv")
agg_user = pd.read_csv(BASE_DIR / "aggregated_user.csv")
map_txn = pd.read_csv(BASE_DIR / "map_transaction.csv")
map_user = pd.read_csv(BASE_DIR / "map_user.csv")

print("=" * 70)
print("PHONEPE PULSE - DATA VALIDATION REPORT")
print("=" * 70)

# 1. Dataset coverage
print("\n1. DATASET COVERAGE")
print("-" * 40)

print("Years:", sorted(agg_txn["year"].unique().tolist()))
print("Quarters:", sorted(agg_txn["quarter"].unique().tolist()))
print("States:", agg_txn["states"].nunique())

print(
    "Transaction categories:",
    agg_txn["trans_type"].nunique()
)

print(
    "Device brands:",
    agg_user["brand"].nunique()
)

print(
    "Device brand names:",
    sorted(agg_user["brand"].unique().tolist())
)

# 2. Overall transaction metrics
print("\n2. TRANSACTION METRICS")
print("-" * 40)

print(
    "Sum of transaction counts:",
    f"{agg_txn['trans_counts'].sum():,.0f}"
)

print(
    "Sum of transaction amounts:",
    f"{agg_txn['amount'].sum():,.2f}"
)

print(
    "Average transaction amount per recorded transaction:",
    f"{agg_txn['amount'].sum() / agg_txn['trans_counts'].sum():,.2f}"
    if agg_txn["trans_counts"].sum() != 0
    else "Not available"
)

# 3. Transaction category summary
print("\n3. TRANSACTION CATEGORY SUMMARY")
print("-" * 40)

category_summary = (
    agg_txn.groupby("trans_type", as_index=False)
    .agg(
        transaction_count=("trans_counts", "sum"),
        transaction_value=("amount", "sum")
    )
    .sort_values("transaction_value", ascending=False)
)

print(category_summary.to_string(index=False))

# 4. State ranking
print("\n4. TOP 10 STATES BY TRANSACTION VALUE")
print("-" * 40)

state_summary = (
    agg_txn.groupby("states", as_index=False)
    .agg(
        transaction_count=("trans_counts", "sum"),
        transaction_value=("amount", "sum")
    )
    .sort_values("transaction_value", ascending=False)
)

print(state_summary.head(10).to_string(index=False))

# 5. User metrics
print("\n5. USER DATA")
print("-" * 40)

print(
    "Sum of quarterly registered-user observations:",
    f"{map_user['registered_user_counts'].sum():,.0f}"
)

print(
    "Sum of aggregated user observations:",
    f"{agg_user['user_counts'].sum():,.0f}"
)

print(
    "Warning: these sums are not necessarily unique registered-user totals."
)

# 6. Check transaction totals at different geographic levels.
print("\n6. TRANSACTION RECONCILIATION")
print("-" * 40)

agg_check = (
    agg_txn.groupby(
        ["states", "year", "quarter"],
        as_index=False
    )
    .agg(
        agg_count=("trans_counts", "sum"),
        agg_amount=("amount", "sum")
    )
)

map_check = (
    map_txn.groupby(
        ["states", "year", "quarter"],
        as_index=False
    )
    .agg(
        map_count=("trans_counts", "sum"),
        map_amount=("amount", "sum")
    )
)

comparison = agg_check.merge(
    map_check,
    on=["states", "year", "quarter"],
    how="outer",
    indicator=True
)

comparison["count_difference"] = (
    comparison["agg_count"] - comparison["map_count"]
)

comparison["amount_difference"] = (
    comparison["agg_amount"] - comparison["map_amount"]
)

print("Compared state-quarter groups:", len(comparison))
print("Groups missing from either dataset:",
      int((comparison["_merge"] != "both").sum()))

print(
    "Groups with transaction-count differences:",
    int((comparison["count_difference"].abs() > 0.01).sum())
)

print(
    "Groups with transaction-value differences above 0.01:",
    int((comparison["amount_difference"].abs() > 0.01).sum())
)
# 7. Investigate transaction-value differences

print("\n7. TRANSACTION VALUE DIFFERENCES")
print("-" * 70)

value_differences = comparison[
    comparison["amount_difference"].abs() > 0.01
].copy()

if value_differences.empty:
    print("No transaction-value differences found.")
else:
    print(
        value_differences[
            [
                "states",
                "year",
                "quarter",
                "agg_amount",
                "map_amount",
                "amount_difference",
            ]
        ].to_string(index=False)
    )

# 8. Inspect transaction amount distribution

print("\n8. TRANSACTION AMOUNT DISTRIBUTION")
print("-" * 70)

print(
    agg_txn["amount"].describe(
        percentiles=[0.25, 0.50, 0.75, 0.90, 0.95, 0.99]
    ).to_string()
)

# 9. Inspect transaction counts

print("\n9. TRANSACTION COUNT DISTRIBUTION")
print("-" * 70)

print(
    agg_txn["trans_counts"].describe().to_string()
)

# 10. Inspect sample raw transaction records

print("\n10. SAMPLE TRANSACTION RECORDS")
print("-" * 70)

print(
    agg_txn[
        [
            "states",
            "year",
            "quarter",
            "trans_type",
            "trans_counts",
            "amount",
        ]
    ].head(10).to_string(index=False)
)
print("\nVALIDATION FINISHED")