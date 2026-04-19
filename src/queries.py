import networkx as nx


def top_merchants(G: nx.DiGraph, n: int = 10) -> list[dict]:
    rows = []
    for _, data in G.nodes(data=True):
        if data.get("node_type") == "merchant":
            rows.append(
                {
                    "merchant": data.get("merchant_name"),
                    "total_spend": data.get("total_spend", 0.0),
                    "transaction_count": data.get("transaction_count", 0),
                }
            )
    return sorted(rows, key=lambda x: x["total_spend"], reverse=True)[:n]


def top_categories(G: nx.DiGraph, n: int = 10) -> list[dict]:
    rows = []
    for _, data in G.nodes(data=True):
        if data.get("node_type") == "category":
            rows.append(
                {
                    "category": data.get("category_name"),
                    "total_spend": data.get("total_spend", 0.0),
                    "transaction_count": data.get("transaction_count", 0),
                }
            )
    return sorted(rows, key=lambda x: x["total_spend"], reverse=True)[:n]


def month_summary(G: nx.DiGraph, month_key: str) -> dict | None:
    node = f"month::{month_key}"
    if node not in G:
        return None
    return dict(G.nodes[node])