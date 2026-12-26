
--A3. Baseline in SQL - OVERALL COMPLIANCE 
--Question: What is the overall SLA compliance among delivered orders?
SELECT
    COUNT(*) AS total_delivered,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS within_10,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*),2) AS compliance_percentage
FROM orders
WHERE status = 'delivered';


