-- E3: X3 Trend Extension - Weekly evening share and compliance

WITH weekly_data AS (SELECT
        CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43 AS week_number,
        CASE
            WHEN CAST(STRFTIME('%H', order_ts) AS INTEGER)
                 BETWEEN 19 AND 21 THEN 1
            ELSE 0
        END AS is_evening,
        CASE
            WHEN delivery_minutes <= 10 THEN 1
            ELSE 0
        END AS is_within
    FROM orders
    WHERE status = 'delivered')
SELECT week_number,
    ROUND(100.0 * SUM(is_evening) / COUNT(*), 2)AS evening_share,
    ROUND(100.0 * SUM(CASE WHEN is_evening = 1
                           THEN is_within ELSE 0 END)/ SUM(is_evening), 2) AS evening_compliance,
    ROUND(100.0 * SUM(CASE WHEN is_evening = 0
                           THEN is_within ELSE 0 END)/ SUM(CASE WHEN is_evening = 0 THEN 1 ELSE 0 END), 2)AS outside_evening_compliance
FROM weekly_data
GROUP BY week_number
ORDER BY week_number;
