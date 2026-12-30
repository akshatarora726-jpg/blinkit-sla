"""A1: remove duplicates and test records, fix city names, add cluster."""
import pandas as pd

raw = pd.read_csv("orders_raw.csv")
stores = pd.read_csv("dark_stores.csv")

dedup = raw.drop_duplicates()
no_test = dedup[dedup["customer_id"] != "test_01"]
clean = no_test.drop(columns="city").merge(stores, on="store_id", how="left", validate="many_to_one")
clean.to_csv("orders_clean.csv", index=False)

table = pd.DataFrame({
    "step": ["Raw rows", "Exact duplicates removed", "Test records removed",
             "Clean rows", "Cancelled", "Delivered"],
    "rows": [len(raw), len(raw) - len(dedup), len(dedup) - len(no_test), len(clean),
             (clean["status"] == "cancelled").sum(), (clean["status"] == "delivered").sum()],
})
print(table.to_string(index=False))