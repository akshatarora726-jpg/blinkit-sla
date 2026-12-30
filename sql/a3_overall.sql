-- A3: What is the overall SLA compliance on delivered orders?
SELECT COUNT(*) AS delivered,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * SUM(delivery_minutes <= 10) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered';