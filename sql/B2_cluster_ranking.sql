-- Question: Which store clusters have the lowest SLA compliance?

-- B2. By dark-store cluster (cluster ranking)
WITH cluster_metrics AS (
    SELECT city,cluster,COUNT(*) AS orders,
        SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) AS late_orders,
        ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END)/COUNT(*),2) AS compliance,
        100.0 * SUM(CASE WHEN delivery_minutes > 10 THEN 1 ELSE 0 END) / COUNT(*) AS late_rate
    FROM orders
    WHERE status = 'delivered'
    GROUP BY city, cluster)
SELECT
    city,cluster,orders,late_orders,compliance,
    DENSE_RANK() OVER (PARTITION BY city ORDER BY late_rate DESC) AS rank
FROM cluster_metrics
ORDER BY city, rank;


