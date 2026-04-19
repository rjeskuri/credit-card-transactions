import re
import pandas as pd

def normalize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Transaction Date"] = pd.to_datetime(df["Transaction Date"], errors="coerce")
    df["Posted Date"] = pd.to_datetime(df["Posted Date"], errors="coerce")

    df["Debit"] = pd.to_numeric(df["Debit"], errors="coerce").fillna(0.0)
    df["Credit"] = pd.to_numeric(df["Credit"], errors="coerce").fillna(0.0)

    # positive = spend, negative = credit/refund
    df["amount"] = df["Debit"] - df["Credit"]

    df["effective_date"] = df["Transaction Date"].fillna(df["Posted Date"])
    df["month_key"] = df["effective_date"].dt.to_period("M").astype(str)
    df["year"] = df["effective_date"].dt.year.astype("Int64")

    df["Description"] = df["Description"].fillna("").astype(str).str.strip()
    df["Category"] = df["Category"].fillna("Unknown").astype(str).str.strip()
    df["Card No."] = df["Card No."].fillna("Unknown").astype(str).str.strip()

    df = df.reset_index(drop=True)
    df["transaction_id"] = [f"txn_{i:06d}" for i in range(len(df))]
    df['merchant'] = df["Description"]
    return df