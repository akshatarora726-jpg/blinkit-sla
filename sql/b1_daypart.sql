-- B1: How does SLA compliance differ by time of day?
WITH delivered AS (
    SELECT delivery_minutes,
           CAST(STRFTIME('%H', order_ts) AS INTEGER) AS hour
    FROM orders_clean
    WHERE status = 'delivered'
)
SELECT CASE
           WHEN hour BETWEEN 7 AND 10 THEN 'Morning'
           WHEN hour BETWEEN 11 AND 14 THEN 'Midday'
           WHEN hour BETWEEN 15 AND 18 THEN 'Afternoon'
           WHEN hour BETWEEN 19 AND 21 THEN 'Evening'
           WHEN hour BETWEEN 22 AND 23 THEN 'Night'
       END AS day_part,
       COUNT(*) AS orders,
       SUM(delivery_minutes > 10) AS late_orders,
       ROUND(100.0 * SUM(delivery_minutes <= 10) / COUNT(*), 2) AS compliance_pct
FROM delivered
GROUP BY day_part
ORDER BY MIN(hour);