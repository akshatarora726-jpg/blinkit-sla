# Dashboard specification: Blinkit delivery SLA (regional review)

Data source: `orders_clean.csv`. Period: 2 to 29 November 2026. Values shown are for City = All.

## Calculated fields
| Field | Definition |
|---|---|
| On Time | `IF [delivery_minutes] <= 10 THEN 1 ELSE 0 END` |
| Compliance | `SUM([On Time]) / COUNT([order_id])` |
| Late Orders | `SUM(1 - [On Time])` |
| Excess Late | `[Late Orders] - COUNT([order_id]) * (3113 / 19772)` (network late rate; update on each refresh) |
| Week | `INT(DATEDIFF('day', #2026-11-02#, [order_ts]) / 7) + 1` |
| Day-part | From `DATEPART('hour', [order_ts])`: Morning 7-10, Midday 11-14, Afternoon 15-18, Evening 19-21, Night 22-23 |
| Meets Target | `[Compliance] >= 0.90` |

All sheets filter `status = delivered`.

## C1. Five worksheets
| # | Question answered | Chart type | Columns | Rows | Marks (colour) | Filters | Values shown |
|---|---|---|---|---|---|---|---|
| 1 | Are we meeting the 90% target? | Big number | none | none | Text: Compliance; colour by Meets Target (red below) | status, City | 84.26% against a 90% target |
| 2 | Is compliance improving or falling? | Line with 90% reference line | Week | Compliance | Single neutral colour | status, City | W1 86.51%, W2 85.52%, W3 83.73%, W4 81.26% |
| 3 | When do we miss the promise? | Bar with 90% reference line | Day-part (in time order) | Compliance | Meets Target (green / red) | status, City | Morning 92.19%, Midday 92.62%, Afternoon 92.83%, Evening 70.26%, Night 92.89% |
| 4 | Which clusters need attention? | Horizontal bar with 90% reference line, sorted by Excess Late | Compliance | Cluster | Meets Target (green at or above 90%, red below) | status, City, Top-N | Top 5: Whitefield 74.46%, Lower Parel 83.43%, Andheri West 83.62%, Powai 83.66%, Bandra 83.72% |
| 5 | Which categories miss most? | Horizontal bar with 90% reference line, sorted ascending | Compliance | Category | Meets Target (green / red) | status, City | Fruits & Vegetables 80.07%, Ice Cream & Frozen 83.07%, Personal Care & Household 84.82%, Grocery & Staples 85.56%, Dairy & Bakery 85.95%, Snacks & Beverages 86.06% |

## C2. Interactivity
**City filter:** single-value list (All, Bengaluru, Mumbai), applied to all worksheets using this data source and added to context, so Top-N ranks clusters within the selected city.

| City | Compliance |
|---|---|
| All | 84.26% |
| Bengaluru | 84.92% |
| Mumbai | 83.60% |

**Top-N parameter:** integer, current value 5, range 3 to 8, step 1. Used as a Top filter on Cluster by Excess Late, on worksheet 4 only. The `status` filter is also added to context.

**Annotations**
| Type | Sheet | Exact text | Values referred to |
|---|---|---|---|
| Mark | 4 (Whitefield bar) | "Whitefield: 74.46%, 242.9 excess late orders" | 2,478 orders, 633 late |
| Point | 2 (week 4) | "Week 4: 81.26%, down 5.25 points from week 1" | Week 1 86.51%, week 4 81.26% |
| Area | 3 (around Evening bar) | "Evening 19:00-21:59: 70.26%; other day-parts above 92%" | 7,387 orders, 2,197 late |

## C3. Layout and refresh
Canvas: 1200 × 768, components in placement order.

| Order | Component | Reason |
|---|---|---|
| 1 | Title, City filter, Top-N control | Set the scope before reading any figure |
| 2 | Compliance big number (top left) | The headline answer is read first |
| 3 | Weekly trend (top right) | Shows whether the headline is getting worse |
| 4 | Day-part chart (middle, full width) | The largest bottleneck gets the most space |
| 5 | Cluster chart (bottom left) | Shows where to act |
| 6 | Category chart (bottom right) | Supporting detail, read last |

**Refresh:** once daily, overnight. The regional review does not act minute by minute, and real-time refresh would need a live pipeline and more database compute and maintenance for no change in the decisions made.