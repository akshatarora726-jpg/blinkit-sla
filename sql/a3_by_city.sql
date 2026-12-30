-- A3: What is SLA compliance in each city?
SELECT city,
       COUNT(*) AS delivered,
       SUM(delivery_minutes <= 10) AS on_time,
       ROUND(100.0 * SUM(delivery_minutes <= 10) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY city
ORDER BY city;