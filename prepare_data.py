import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).parent
OUTPUT_DIR = BASE_DIR / "cleaned_data"

OUTPUT_DIR.mkdir(exist_ok=True)

FILES = [
    "aggregated_transaction.csv",
    "aggregated_user.csv",
    "map_transaction.csv",
    "map_user.csv",
    "top_transaction.csv",
    "top_user.csv",
]

print("=" * 60)
print("PHONEPE PULSE - DATA PREPARATION")
print("=" * 60)

for filename in FILES:
    input_path = BASE_DIR / filename
    output_path = OUTPUT_DIR / filename

    print(f"\nProcessing: {filename}")

    try:
        df = pd.read_csv(input_path)
        original_rows = len(df)

        # Remove the unnecessary exported index column.
        df = df.loc[
            :,
            ~df.columns.str.match(r"^Unnamed:\s*\d+$")
        ].copy()

        # Standardize column names.
        df.columns = [
            column.strip().lower()
            for column in df.columns
        ]

        # Standardize text values.
        for column in df.select_dtypes(
            include=["object"]
        ).columns:
            df[column] = df[column].str.strip().str.lower()

        # Convert numerical columns.
        numeric_columns = [
            "year",
            "quarter",
            "trans_counts",
            "amount",
            "user_counts",
            "registered_user_counts",
            "percentage",
        ]

        for column in numeric_columns:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column],
                    errors="raise"
                )

        # Validate year and quarter.
        if "year" in df.columns:
            if not df["year"].between(2000, 2100).all():
                raise ValueError("Unexpected year values.")

        if "quarter" in df.columns:
            if not df["quarter"].isin([1, 2, 3, 4]).all():
                raise ValueError("Invalid quarter values.")

        # Report data quality.
        print(f"Original rows: {original_rows}")
        print(f"Final rows: {len(df)}")
        print(f"Columns: {df.columns.tolist()}")
        print(f"Missing values: {df.isna().sum().sum()}")
        print(f"Duplicate rows: {df.duplicated().sum()}")

        df.to_csv(output_path, index=False)

        print(f"Saved successfully: {output_path.name}")

    except Exception as error:
        print(f"ERROR: {error}")

print("\nDATA PREPARATION FINISHED")