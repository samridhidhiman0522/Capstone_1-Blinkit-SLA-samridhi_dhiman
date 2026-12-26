-- Question: How does SLA compliance change week by week?


--compliance by week 
SELECT
    CAST(STRFTIME('%W', order_ts) AS INTEGER) -43 AS week_number,
    COUNT(*) AS total_delivered,
    SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) AS within_10,
    ROUND(
        100.0 * SUM(CASE WHEN delivery_minutes <= 10 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_percentage
FROM orders
WHERE status = 'delivered'
GROUP BY STRFTIME('%W', order_ts)
ORDER BY week_number;




--STRFTIME() returns the week number as text, so CAST converts it into an integer.We subtract 43 to renumber the weeks eg. Original week 44	Displayed week 1
-- compliance decreased from 86.51% in Week 1 to 81.26% in Week 4.
