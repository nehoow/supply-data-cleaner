import pandas as pd
import os
from datetime import datetime

RAWFILE = "data/raw_sales.csv"
OUTPUT_DIR ="output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_data(filepath):
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} rows from {filepath}")
    print(f"Columns: {list(df.columns)}\n")
    return df

def clean_data(df):
    
    # Fix customer names (title case)
    df["customer_name"] = df["customer_name"].str.title()

    # Fill missing quantity with 1 (assume 1 if blank)
    missing_qty = df["quantity"].isna().sum()
    df["quantity"] = df["quantity"].fillna(1).astype(int)
    print(f"Filled {missing_qty} missing quantity values with 1.")

    # Drow rows with no customer name
    before = len(df)
    df = df.dropna(subset=["customer_name"])
    print(f"Dropped {before - len(df)} rows with missing customer name.")

    # Standarise date format
    df["date"] = pd.to_datetime(df["date"], dayfirst=False, errors="coerce")
    bad_date = df["date"].isna().sum()
    df = df.dropna(subset=["date"])
    print(f"Dropped {bad_date} rows with bad unparseable dates")

    # Fill missing region
    df["region"] = df["region"].fillna("Unknown")

    # Add a revenue column
    df["revenue"] = df["price"] * df["quantity"]

    print(f"Clean dataset {len(df)} rows \n")
    return df

def analyze(df):
    print("=====SUMMARY=====")
    print(f"Total Revenue: ₱{df["revenue"].sum():,.2f}")
    print(f"Orders: {len(df)}")
    print(f"\n Revenue by region:")
    print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))
    print(f"\n Top products by units sold:")
    print(df.groupby("product")["quantity"].sum().sort_values(ascending=False))

def export(df):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # export to clean csv
    csv_path = f"{OUTPUT_DIR}/clean_sales_{timestamp}.csv"
    df.to_csv(csv_path, index=False)
    print(f"Saved clean CSV: {csv_path}")

    # export summary excel
    summary = df.groupby("region").agg(
        total_revenue = ("revenue", "sum"),
        total_order = ("order_id", "count")
    ).reset_index()

    xl_path = f"{OUTPUT_DIR}/summary_{timestamp}.xlsx"
    with pd.ExcelWriter(xl_path) as writer:
        df.to_excel(writer, sheet_name="Clean Data", index = False)
        summary.to_excel(writer, sheet_name="By region", index=False)
    print(f"Saved Excel report: {xl_path}")

if __name__ == "__main__":
    df = load_data(RAWFILE)
    df = clean_data(df)
    analyze(df)
    export(df)
