from pathlib import Path
from src.loaders import load_transactions
from src.normalize import normalize_transactions
from src.graph_builder import build_graph
from src.queries import top_merchants, top_categories, month_summary


def main() -> None:
    file_path = Path("data/raw/transactions.csv")  # change this to your actual file name

    df = load_transactions(file_path)
    df = normalize_transactions(df)

    G = build_graph(df)

    print(f"Loaded {len(df)} transactions")
    print(f"Graph nodes: {G.number_of_nodes()}")
    print(f"Graph edges: {G.number_of_edges()}")

    print("\nTop merchants:")
    for row in top_merchants(G, n=5):
        print(row)

    print("\nTop categories:")
    for row in top_categories(G, n=5):
        print(row)

    print("\nMonth summary for first month found:")
    first_month = sorted(df["month_key"].dropna().unique())[0]
    print(month_summary(G, first_month))


if __name__ == "__main__":
    main()