## A1. Clean the data
```
                    step  rows
                Raw rows 20702
Exact duplicates removed   240
    Test records removed    30
              Clean rows 20432
               Cancelled   660
               Delivered 19772
```
- Duplicates: keeping them would count 240 orders twice and inflate order and late-order counts.
- Test records: keeping them would add 30 fake deliveries of 1.0 minute, all counted as on time.
- City merge: without it, spelling variants split each city into several groups, so city totals and compliance would be wrong.
- Cluster column: without it, delivery times could not be compared by cluster.
## A2. KPI card

| Field | Value |
|---|---|
| Name | SLA Compliance |
| Definition | Share of delivered orders that arrive within 10 minutes of ordering |
| Question Answered | How often do we keep the 10-minute promise? |
| Formula | delivered orders with delivery_minutes <= 10 ÷ all delivered orders × 100 |
| Counted On | Delivered orders in the cleaned data (cancelled orders excluded), 2 to 29 November 2026 |
| Cut By | City, week, day-part, dark-store cluster, product category |
| Target | 90% in every city |
| Starting Point | 84.26% overall |
| Owner | Regional operations director |
| Source | orders_clean.csv, built by clean.py from the output of make_data.py |

```
A2
Delivered orders: 19772
On time (<= 10): 16659  compliance: 84.26%
On time (<  10): 16486  compliance: 83.38%
Exactly 10.0 minutes: 173
```

I publish **84.26% (<= 10)**, because the brief defines an order at exactly 10 minutes as on time. 173 delivered orders sit at exactly 10.0 minutes. Using `<` would wrongly count them as late and lower compliance by 0.88 percentage points.
## A3. Baseline in SQL
Queries are in `sql/`; `analysis.py` runs them and repeats the overall and city figures in pandas.
```
A3 (SQL)
 delivered  on_time  compliance_pct
     19772    16659           84.26

     city  delivered  on_time  compliance_pct
Bengaluru       9825     8343           84.92
   Mumbai       9947     8316           83.60

 week  delivered  on_time  compliance_pct
    1       4936     4270           86.51
    2       4960     4242           85.52
    3       4935     4132           83.73
    4       4941     4015           81.26

A3 (pandas)
Overall: 84.26%
city
Bengaluru    84.92
Mumbai       83.60
SQL and pandas agree: True
```
SQL and pandas give the same overall and city figures. Both cities are below the 90% target, with Mumbai (83.60%) lower than Bengaluru (84.92%). Compliance fell every week, from 86.51% in week 1 to 81.26% in week 4, a drop of 5.25 percentage points.
## A4. Stakeholders

| | Low interest | High interest |
|---|---|---|
| **High influence** | **Keep satisfied:** Finance. Send a short monthly summary and involve them when a fix needs money. | **Manage closely:** Regional operations director, city operations heads. Review results weekly and agree actions together. |
| **Low influence** | **Monitor:** Data team. Contact them when there is a data quality issue or a refresh fails. | **Keep informed:** Dark-store managers. Share their cluster's compliance weekly and collect feedback. |

| Ask | Need | Build |
|---|---|---|
| "Find out where the 10-minute misses come from." | Know which times, clusters and categories produce the most late orders, so effort goes there first. | A diagnosis of the top 3 bottlenecks, a regional dashboard and a decision memo. |

**Need sentence:** The regional operations director needs to review late-delivery bottlenecks weekly so that fixes can be directed to the segments that move both cities towards 90% compliance.
## B1. Compliance by time of day
Query: `sql/b1_daypart.sql`
```
 day_part  orders  late_orders  compliance_pct
  Morning    3509          274           92.19
   Midday    3253          240           92.62
Afternoon    3739          268           92.83
  Evening    7387         2197           70.26
    Night    1884          134           92.89
```
Evening (19:00 to 21:59) is the only day-part below the 90% target, at 70.26% compliance against 92.19% to 92.89% in the other four.
## B2. Compliance by dark-store cluster
Query: `sql/b2_cluster.sql` (rank 1 = worst late rate in that city)
```
     city      cluster  orders  late_orders  compliance_pct  rank_in_city
Bengaluru   Whitefield    2478          633           74.46             1
Bengaluru  Koramangala    2473          289           88.31             2
Bengaluru  Indiranagar    2399          276           88.50             3
Bengaluru   HSR Layout    2475          284           88.53             4
   Mumbai  Lower Parel    2534          420           83.43             1
   Mumbai Andheri West    2466          404           83.62             2
   Mumbai        Powai    2460          402           83.66             3
   Mumbai       Bandra    2487          405           83.72             4
```
Whitefield stands apart at 74.46% compliance, while the Mumbai ranks are not meaningful because all four clusters lie between 83.43% and 83.72%, a spread of only 0.29 percentage points.
## B3. Compliance by category
```
                           orders  compliance_pct
category
Fruits & Vegetables          3874           80.07
Ice Cream & Frozen           2387           83.07
Personal Care & Household    1877           84.82
Grocery & Staples            5429           85.56
Dairy & Bakery               2912           85.95
Snacks & Beverages           3293           86.06
```
Two weakest categories against the other four, split by city and by period:
```
group                  Bengaluru  Mumbai  Evening  Other hours
Fruits & Vegetables        85.99   74.34    61.35        88.77
Ice Cream & Frozen         81.89   84.23    72.34        93.67
Other four categories      85.14   86.18    71.96        93.64
```
Fruits & Vegetables weakness survives in Mumbai (74.34% against 86.18% for the other four) and in both time periods, but not in Bengaluru (85.99% against 85.14%). Ice Cream & Frozen weakness does not survive the time split (72.34% against 71.96% in Evening, 93.67% against 93.64% in other hours), so it looks weak mainly because more of its orders fall in Evening.
## B4. Top 3 bottleneck patterns
excess late orders = late orders in segment − orders in segment × overall late rate (15.74%)

| Rank | Segment | Orders | Compliance | Excess late orders |
|---|---|---|---|---|
| 1 | Evening (19 to 21) | 7,387 | 70.26% | 1,034.0 |
| 2 | Whitefield cluster | 2,478 | 74.46% | 242.9 |
| 3 | Mumbai × Fruits & Vegetables | 1,968 | 74.34% | 195.1 |

1. **Evening:** orders placed from 19:00 to 21:59 are late far more often than at any other time. *Hypothesis:* order volume at the evening peak exceeds picking, packing or rider capacity.
2. **Whitefield:** this cluster is late far more often than the other Bengaluru clusters. *Hypothesis:* its customers are farther from the dark stores, so travel takes longer.
3. **Mumbai Fruits & Vegetables:** these orders are late far more often than the same category in Bengaluru. *Hypothesis:* extra sorting, weighing or quality checks in Mumbai stores slow down packing.
## B5. Evidence check
gap = mean minutes (segment) − mean minutes (comparison), 95% CI = gap ± 1.96 × SE
```
Evening vs other day-parts: n=7387 vs 12385, gap=2.08 min, 95% CI [2.00, 2.15], includes zero: False
Whitefield vs other clusters: n=2478 vs 17294, gap=1.34 min, 95% CI [1.23, 1.45], includes zero: False
Mumbai F&V vs other Mumbai categories: n=1968 vs 7979, gap=1.33 min, 95% CI [1.20, 1.45], includes zero: False
Ice Cream vs Grocery, all hours: n=2387 vs 5429, gap=0.23 min, 95% CI [0.10, 0.36], includes zero: False
Ice Cream vs Grocery, outside Evening: n=1201 vs 3441, gap=-0.11 min, 95% CI [-0.25, 0.02], includes zero: True
```
The three B4 patterns have intervals that exclude zero, so their slower delivery times are unlikely to be chance. Ice Cream & Frozen looks slower than Grocery & Staples over all hours (interval excludes zero), but not outside Evening (interval includes zero), so it is not a bottleneck in its own right; its apparent gap comes from timing.
## C1 to C3. Dashboard specification
See `dashboard_spec.md`.
## D1. First-read prompt
```
Task: Give a first read of orders_raw.csv.

Context: One row per order record. Columns: order_id (text), customer_id (text), store_id (text), city (text), order_ts (datetime), category (text), items (integer), order_value_inr (integer, INR), distance_km (decimal), delivery_minutes (decimal, blank if cancelled), status (delivered or cancelled). A delivered order is on time when delivery_minutes <= 10.

Constraints: Use only the listed columns. Compute every figure with code. List assumptions instead of guessing. If a number cannot be computed from this data, say so. Do not state causes the data cannot show.

Format:
1. Rows, columns and date range.
2. Column profile: type, missing values, distinct values.
3. Quality issues found.
4. Three headline numbers, each with the code used.
5. Questions for the data owner.
```
## D2. Audit of the AI draft

**1.** Claim: "The file holds 20,702 orders from 2 to 29 November 2026."
Correct: 20,702 is the raw row count; there are 20,432 orders after cleaning (19,772 delivered).
Proof: `len(raw), len(orders)`
Error type: counting uncleaned rows

**2.** Claim: "Mumbai delivered 3,380 orders."
Correct: 9,947. The figure 3,380 counts only raw rows spelt exactly "Mumbai".
Proof: `(delivered["city"] == "Mumbai").sum()`
Error type: inconsistent category labels

**3.** Claim: "Average customer satisfaction is 4.2 out of 5 across all clusters."
Correct: cannot be computed; there is no satisfaction column.
Proof: `list(raw.columns)`
Error type: fabricated data

**4.** Claim: "The average delivery takes 7.7 minutes, so the 10-minute promise is met for almost every order."
Correct: the mean is 7.68 minutes, but 3,113 delivered orders (15.74%) are late.
Proof: `(minutes > 10).sum(), (minutes > 10).mean()`
Error type: misleading use of an average

**5.** Claim: "The fastest delivery took 1.0 minute, a new record."
Correct: 1.0 comes from test records; the fastest real delivery is 2.6 minutes.
Proof: `minutes.min()` and `raw.loc[raw["customer_id"] == "test_01", "delivery_minutes"].unique()`
Error type: test data contamination

**6.** Claim: "Compliance fell from 86.5% in week 1 to 81.3% in week 4, a 12-point drop."
Correct: the drop is 5.25 percentage points (86.51% to 81.26%).
Proof: `weekly.iloc[0] - weekly.iloc[-1]`
Error type: arithmetic error

**7.** Claim: "Late deliveries are caused by a shortage of riders."
Correct: cause unknown; the data has no rider or staffing columns.
Proof: `[c for c in raw.columns if "rider" in c.lower()]` returns `[]`
Error type: unsupported causal claim

**8.** Claim: "Delays are skyrocketing everywhere, so the worst cluster should be closed."
Correct: the weekly fall is in Evening (75.81% to 64.91%); other hours stay between 92.29% and 93.04%. Nothing here supports closing a cluster.
Proof: `segments.groupby([week, period])["on_time"].mean()`
Error type: overgeneralisation and unsupported recommendation
## D3. Reusable pipeline
`pipeline.py` has `clean(raw, stores)`, `check(raw, clean)` and `summarize(clean)`; the raw file name is set in `RAW_FILE`.
```
                    step  rows
                Raw rows 20702
Exact duplicates removed   240
    Test records removed    30
              Clean rows 20432
               Cancelled   660
               Delivered 19772

Overall compliance: 84.26%

Compliance by city (%)
city
Bengaluru    84.92
Mumbai       83.60

Worst cluster: Whitefield (74.46%)
```
## E1. Decision memo
**To:** Regional Operations Director

### Decision Required
Approve targeted fixes for three delivery bottlenecks, starting with the Evening peak.

### What We Found
Compliance is 84.26% against the 90% target; both Bengaluru (84.92%) and Mumbai (83.60%) miss it. It fell from 86.51% in week 1 to 81.26% in week 4. Over the same weeks, Evening compliance fell from 75.81% to 64.91%, while other hours held between 92.29% and 93.04%.

Two apparent problems are not real bottlenecks. Ice Cream & Frozen looks weak, but outside Evening it is no slower than Grocery & Staples (95% interval includes zero). Mumbai cluster ranks are not meaningful: all four lie between 83.43% and 83.72%.

Distance matters separately: excluding Whitefield, compliance is 91.08% under 1.0 km and 71.54% over 1.5 km.

### Evidence
| Pattern | Orders | Compliance | Benchmark | Excess late orders | Extra minutes (95% CI) |
|---|---|---|---|---|---|
| Evening (19:00 to 21:59) | 7,387 | 70.26% | Other day-parts: 92.19% to 92.89% | 1,034.0 | 2.08 (2.00 to 2.15) vs all other day-parts |
| Whitefield | 2,478 | 74.46% | Other Bengaluru clusters: 88.31% to 88.53% | 242.9 | 1.34 (1.23 to 1.45) vs all other clusters |
| Mumbai Fruits & Vegetables | 1,968 | 74.34% | Bengaluru Fruits & Vegetables: 85.99% | 195.1 | 1.33 (1.20 to 1.45) vs other Mumbai categories |

### Recommendation
1. **Audit** Evening picking, packing and rider waiting times in both cities. Owner: city operations heads. Due: 15 January 2027.
2. **Trial** added Evening capacity in selected stores and compare compliance with the other stores. Owner: city operations heads. Due: 31 January 2027.
3. **Map** Whitefield delivery distances and assess store coverage. Owner: Bengaluru operations head. Due: 31 January 2027.
4. **Time** Fruits & Vegetables packing steps in Mumbai and Bengaluru stores. Owner: dark-store managers. Due: 22 January 2027.

### Next Steps
Data team to start recording picking and packing timestamps, rider waiting and staffing by 31 January 2027. Review progress weekly.

### Limitations
The data is synthetic and covers four weeks. The causes of the Evening and Mumbai Fruits & Vegetables delays are unknown. Distance is associated with Whitefield's delays but may not explain all of them. The three patterns overlap, so their excess late orders should not be added.
## E2. For dark-store managers

**What "84% compliance" means**
Out of every 100 delivered orders, about 84 reached the customer within 10 minutes. The other 16 were late. Our target is at least 90 on time.

**Why an average under 8 minutes is not enough**
We promise 10 minutes on each order, not on average. A very fast order can hide a very slow one. For example, deliveries of 5 and 11 minutes average 8 minutes, yet one of those two customers was let down. So count how many orders were late.

**What a 95% interval tells you**
When we compare two groups, the difference we measure could be partly luck. The interval is a sensible range for the real difference. For example, Evening orders take between 2.00 and 2.15 minutes longer than other orders, on average. The whole range is above zero, so the slowdown is very unlikely to be chance. If a range includes zero, we cannot be sure there is any difference. The interval does not tell us why orders are slower.
## E3. Extension X1: distance
Query: `sql/e3_distance.sql`
```
               scope  distance_bucket  orders  late_orders  compliance_pct
        All clusters  1. Under 1.0 km   10339          926           91.04
        All clusters 2. 1.0 to 1.5 km    5545          997           82.02
        All clusters   3. Over 1.5 km    3888         1190           69.39
Excluding Whitefield  1. Under 1.0 km   10023          894           91.08
Excluding Whitefield 2. 1.0 to 1.5 km    4822          889           81.56
Excluding Whitefield   3. Over 1.5 km    2449          697           71.54
group
Other clusters    0.92
Whitefield        1.65
```
Distance is a bottleneck in its own right: without Whitefield, compliance still falls from 91.08% under 1.0 km to 81.56% at 1.0 to 1.5 km and 71.54% over 1.5 km. Whitefield's mean distance is 1.65 km against 0.92 km for other clusters, which is consistent with distance contributing to its low compliance.