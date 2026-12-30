"""D3: reusable pipeline: clean the raw orders, check the counts, summarise compliance."""
import pandas as pd

RAW_FILE = "orders_raw.csv"


def clean(raw, stores):
    """Drop exact duplicates and test records, then take city and cluster from the store list."""
    rows = raw.drop_duplicates()
    rows = rows[rows["customer_id"] != "test_01"]
    return rows.drop(columns="city").merge(stores, on="store_id", how="left", validate="many_to_one")


def check(raw, clean):
    """Print the reconciliation from raw rows to delivered orders."""
    dedup_rows = len(raw.drop_duplicates())
    table = pd.DataFrame({
        "step": ["Raw rows", "Exact duplicates removed", "Test records removed",
                 "Clean rows", "Cancelled", "Delivered"],
        "rows": [len(raw), len(raw) - dedup_rows, dedup_rows - len(clean), len(clean),
                 (clean["status"] == "cancelled").sum(), (clean["status"] == "delivered").sum()],
    })
    print(table.to_string(index=False))


def summarize(clean):
    """Print overall compliance, compliance by city and the worst cluster."""
    delivered = clean[clean["status"] == "delivered"]
    on_time = delivered.assign(on_time=delivered["delivery_minutes"] <= 10)
    print(f"\nOverall compliance: {on_time['on_time'].mean() * 100:.2f}%")
    print("\nCompliance by city (%)")
    print(on_time.groupby("city")["on_time"].mean().mul(100).round(2).to_string())
    by_cluster = on_time.groupby("cluster")["on_time"].mean().mul(100)
    print(f"\nWorst cluster: {by_cluster.idxmin()} ({by_cluster.min():.2f}%)")


if __name__ == "__main__":
    raw_orders = pd.read_csv(RAW_FILE)
    clean_orders = clean(raw_orders, pd.read_csv("dark_stores.csv"))
    check(raw_orders, clean_orders)
    summarize(clean_orders)