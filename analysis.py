"""Analysis on the cleaned orders."""
import sqlite3
from pathlib import Path

import pandas as pd

orders = pd.read_csv("orders_clean.csv")
delivered = orders[orders["status"] == "delivered"]
minutes = delivered["delivery_minutes"]

# A2: compliance with <= 10 and < 10
print("A2")
print(f"Delivered orders: {len(delivered)}")
print(f"On time (<= 10): {(minutes <= 10).sum()}  compliance: {(minutes <= 10).mean() * 100:.2f}%")
print(f"On time (<  10): {(minutes < 10).sum()}  compliance: {(minutes < 10).mean() * 100:.2f}%")
print(f"Exactly 10.0 minutes: {(minutes == 10).sum()}")

# A3: the SQL baseline
con = sqlite3.connect("qc.db")
orders.to_sql("orders_clean", con, if_exists="replace", index=False)


def run_sql(name):
    return pd.read_sql(Path("sql", name).read_text(), con)


sql_overall = run_sql("a3_overall.sql")
sql_city = run_sql("a3_by_city.sql")
print("\nA3 (SQL)")
for table in (sql_overall, sql_city, run_sql("a3_by_week.sql")):
    print(table.to_string(index=False), end="\n\n")

# A3: the same overall and city figures in pandas
on_time = delivered.assign(on_time=minutes <= 10)
pd_overall = round(on_time["on_time"].mean() * 100, 2)
pd_city = on_time.groupby("city")["on_time"].mean().mul(100).round(2)
print("A3 (pandas)")
print(f"Overall: {pd_overall:.2f}%")
print(pd_city.to_string())
agree = (pd_overall == sql_overall["compliance_pct"].iloc[0]
         and pd_city.tolist() == sql_city["compliance_pct"].tolist())
print(f"SQL and pandas agree: {agree}")

# B1: compliance by day-part
print("\nB1")
print(run_sql("b1_daypart.sql").to_string(index=False))

# B2: cluster ranking inside each city
print("\nB2")
print(run_sql("b2_cluster.sql").to_string(index=False))

# B3: compliance by category, then split the two weakest
print("\nB3")
rows = on_time.assign(
    period=pd.to_datetime(on_time["order_ts"]).dt.hour.between(19, 21).map({True: "Evening", False: "Other hours"})
)


def compliance(data, by):
    table = data.groupby(by)["on_time"].agg(orders="size", compliance_pct="mean")
    table["compliance_pct"] = (table["compliance_pct"] * 100).round(2)
    return table


by_category = compliance(rows, "category").sort_values("compliance_pct")
print(by_category.to_string())
weakest = rows[rows["category"].isin(by_category.index[:2])]
others = rows[~rows["category"].isin(by_category.index[:2])]
for split in ("city", "period"):
    print(f"\nTwo weakest categories by {split}")
    print(compliance(weakest, ["category", split]).to_string())
    print(f"\nOther four categories by {split}")
    print(compliance(others, split).to_string())

# B4: excess late orders in three segment families
print("\nB4")
segments = rows.assign(
    late=~rows["on_time"],
    day_part=pd.cut(pd.to_datetime(rows["order_ts"]).dt.hour, bins=[6, 10, 14, 18, 21, 23],
                    labels=["Morning", "Midday", "Afternoon", "Evening", "Night"]),
)
overall_late_rate = segments["late"].mean()
print(f"Overall late rate: {overall_late_rate * 100:.2f}%")


def excess_late(by):
    table = segments.groupby(by, observed=True)["late"].agg(orders="size", late_orders="sum")
    table["compliance_pct"] = (100 * (1 - table["late_orders"] / table["orders"])).round(2)
    table["excess_late"] = (table["late_orders"] - table["orders"] * overall_late_rate).round(1)
    return table.sort_values("excess_late", ascending=False)


for family in ("day_part", "cluster", ["city", "category"]):
    print()
    print(excess_late(family).to_string())

# B5: 95% confidence intervals for gaps in mean delivery minutes
print("\nB5")


def gap_ci(label, segment, comparison):
    a, b = segment["delivery_minutes"], comparison["delivery_minutes"]
    gap = a.mean() - b.mean()
    se = (a.std() ** 2 / len(a) + b.std() ** 2 / len(b)) ** 0.5
    low, high = gap - 1.96 * se, gap + 1.96 * se
    print(f"{label}: n={len(a)} vs {len(b)}, gap={gap:.2f} min, "
          f"95% CI [{low:.2f}, {high:.2f}], includes zero: {low <= 0 <= high}")


evening = segments["day_part"] == "Evening"
whitefield = segments["cluster"] == "Whitefield"
mumbai = segments[segments["city"] == "Mumbai"]
fruit = mumbai["category"] == "Fruits & Vegetables"
gap_ci("Evening vs other day-parts", segments[evening], segments[~evening])
gap_ci("Whitefield vs other clusters", segments[whitefield], segments[~whitefield])
gap_ci("Mumbai F&V vs other Mumbai categories", mumbai[fruit], mumbai[~fruit])
for label, data in (("all hours", segments), ("outside Evening", segments[~evening])):
    gap_ci(f"Ice Cream vs Grocery, {label}",
           data[data["category"] == "Ice Cream & Frozen"],
           data[data["category"] == "Grocery & Staples"])

# D2: proof for each error in the AI draft
print("\nD2")
raw = pd.read_csv("orders_raw.csv")
print("1.", len(raw), "raw rows,", len(orders), "clean orders")
print("2.", (delivered["city"] == "Mumbai").sum(), "Mumbai delivered;",
      ((raw["city"] == "Mumbai") & (raw["status"] == "delivered")).sum(), "raw rows spelt exactly 'Mumbai'")
print("3.", list(raw.columns))
print("4.", f"mean {minutes.mean():.2f} min,", (minutes > 10).sum(), "late,", f"{(minutes > 10).mean() * 100:.2f}% late")
print("5.", "raw min", raw["delivery_minutes"].min(), "| clean min", minutes.min(),
      "| test minutes", raw.loc[raw["customer_id"] == "test_01", "delivery_minutes"].unique())
weekly = run_sql("a3_by_week.sql")["compliance_pct"]
print("6.", f"{weekly.iloc[0]} - {weekly.iloc[-1]} = {weekly.iloc[0] - weekly.iloc[-1]:.2f} points")
print("7.", "rider columns:", [c for c in raw.columns if "rider" in c.lower()])
week = (pd.to_datetime(segments["order_ts"]).dt.day - 2) // 7 + 1
period = evening.map({True: "Evening", False: "Other hours"})
print("8.")
print(segments.groupby([week.rename("week"), period.rename("period")])["on_time"].mean().mul(100).round(2).unstack().to_string())

# E3 (X1): compliance by distance bucket
print("\nE3")
print(run_sql("e3_distance.sql").to_string(index=False))
group = whitefield.map({True: "Whitefield", False: "Other clusters"}).rename("group")
print(segments.groupby(group)["distance_km"].mean().round(2).to_string())