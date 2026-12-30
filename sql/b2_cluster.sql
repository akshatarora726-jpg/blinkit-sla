-- B2: Which dark-store clusters have the worst late rate inside each city?
WITH cluster_stats AS (
    SELECT city,
           cluster,
           COUNT(*) AS orders,
           SUM(delivery_minutes > 10) AS late_orders,
           1.0 * SUM(delivery_minutes > 10) / COUNT(*) AS late_rate
    FROM orders_clean
    WHERE status = 'delivered'
    GROUP BY city, cluster
)
SELECT city,
       cluster,
       orders,
       late_orders,
       ROUND(100.0 * (1 - late_rate), 2) AS compliance_pct,
       DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS rank_in_city
FROM cluster_stats
ORDER BY city, rank_in_city;