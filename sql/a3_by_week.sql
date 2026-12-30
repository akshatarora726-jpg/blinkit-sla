-- A3: What is SLA compliance in each of the four weeks?
SELECT CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week,
       COUNT(*) AS delivered,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * SUM(delivery_minutes <= 10) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY week
ORDER BY week;