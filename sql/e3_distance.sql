-- E3 (X1): Is distance a bottleneck in its own right, with and without the weakest cluster?
WITH delivered AS (
    SELECT cluster,
           delivery_minutes,
           CASE
               WHEN distance_km < 1.0 THEN '1. Under 1.0 km'
               WHEN distance_km <= 1.5 THEN '2. 1.0 to 1.5 km'
               ELSE '3. Over 1.5 km'
           END AS distance_bucket
    FROM orders_clean
    WHERE status = 'delivered'
),
scoped AS (
    SELECT 'All clusters' AS scope, * FROM delivered
    UNION ALL
    SELECT 'Excluding Whitefield' AS scope, * FROM delivered WHERE cluster <> 'Whitefield'
)
SELECT scope,
       distance_bucket,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * SUM(delivery_minutes <= 10) / COUNT(*), 2) AS compliance_pct
FROM scoped
GROUP BY scope, distance_bucket
ORDER BY scope, distance_bucket;