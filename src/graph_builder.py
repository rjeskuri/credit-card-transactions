import networkx as nx
import pandas as pd


def build_graph(df: pd.DataFrame) -> nx.DiGraph:
    G = nx.DiGraph()

    for _, row in df.iterrows():
        txn_node = f"transaction::{row['transaction_id']}"
        merchant_node = f"merchant::{row['merchant']}"
        category_node = f"category::{row['Category']}"
        month_node = f"month::{row['month_key']}"

        G.add_node(
            txn_node,
            node_type="transaction",
            transaction_id=row["transaction_id"],
            transaction_date=str(row["Transaction Date"].date()) if pd.notnull(row["Transaction Date"]) else None,
            posted_date=str(row["Posted Date"].date()) if pd.notnull(row["Posted Date"]) else None,
            effective_date=str(row["effective_date"].date()) if pd.notnull(row["effective_date"]) else None,
            description=row["Description"],
            merchant=row["merchant"],
            category=row["Category"],
            card_no=row["Card No."],
            amount=float(row["amount"]),
            debit=float(row["Debit"]),
            credit=float(row["Credit"]),
        )

        if merchant_node not in G:
            G.add_node(
                merchant_node,
                node_type="merchant",
                merchant_name=row["merchant"],
            )

        if category_node not in G:
            G.add_node(
                category_node,
                node_type="category",
                category_name=row["Category"],
            )

        if month_node not in G:
            G.add_node(
                month_node,
                node_type="month",
                month_key=row["month_key"],
            )

        G.add_edge(txn_node, merchant_node, edge_type="AT_MERCHANT", amount=float(row["amount"]))
        G.add_edge(txn_node, category_node, edge_type="IN_CATEGORY", amount=float(row["amount"]))
        G.add_edge(txn_node, month_node, edge_type="IN_MONTH", amount=float(row["amount"]))

    add_summary_attributes(G, df)
    add_month_sequence_edges(G, df)

    return G


def add_summary_attributes(G: nx.DiGraph, df: pd.DataFrame) -> None:
    merchant_summary = (
        df.groupby("merchant", dropna=False)
        .agg(
            total_spend=("amount", "sum"),
            transaction_count=("transaction_id", "count"),
            avg_transaction=("amount", "mean"),
        )
        .reset_index()
    )

    for _, row in merchant_summary.iterrows():
        node = f"merchant::{row['merchant']}"
        if node in G:
            G.nodes[node]["total_spend"] = float(row["total_spend"])
            G.nodes[node]["transaction_count"] = int(row["transaction_count"])
            G.nodes[node]["avg_transaction"] = float(row["avg_transaction"])

    category_summary = (
        df.groupby("Category", dropna=False)
        .agg(
            total_spend=("amount", "sum"),
            transaction_count=("transaction_id", "count"),
            avg_transaction=("amount", "mean"),
        )
        .reset_index()
    )

    for _, row in category_summary.iterrows():
        node = f"category::{row['Category']}"
        if node in G:
            G.nodes[node]["total_spend"] = float(row["total_spend"])
            G.nodes[node]["transaction_count"] = int(row["transaction_count"])
            G.nodes[node]["avg_transaction"] = float(row["avg_transaction"])

    month_summary = (
        df.groupby("month_key", dropna=False)
        .agg(
            total_spend=("amount", "sum"),
            transaction_count=("transaction_id", "count"),
            avg_transaction=("amount", "mean"),
        )
        .reset_index()
        .sort_values("month_key")
    )

    for _, row in month_summary.iterrows():
        node = f"month::{row['month_key']}"
        if node in G:
            G.nodes[node]["total_spend"] = float(row["total_spend"])
            G.nodes[node]["transaction_count"] = int(row["transaction_count"])
            G.nodes[node]["avg_transaction"] = float(row["avg_transaction"])


def add_month_sequence_edges(G: nx.DiGraph, df: pd.DataFrame) -> None:
    month_summary = (
        df.groupby("month_key", dropna=False)
        .agg(total_spend=("amount", "sum"))
        .reset_index()
        .sort_values("month_key")
        .reset_index(drop=True)
    )

    for i in range(len(month_summary) - 1):
        current_month = month_summary.loc[i, "month_key"]
        next_month = month_summary.loc[i + 1, "month_key"]

        current_total = float(month_summary.loc[i, "total_spend"])
        next_total = float(month_summary.loc[i + 1, "total_spend"])

        delta = next_total - current_total
        pct_change = None if current_total == 0 else delta / current_total

        G.add_edge(
            f"month::{current_month}",
            f"month::{next_month}",
            edge_type="NEXT_MONTH",
            spend_delta=delta,
            spend_pct_change=pct_change,
        )