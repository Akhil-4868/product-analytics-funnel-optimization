-- Conversion and order value by variant (significance is tested in Python)
SELECT variant, COUNT(*) AS users, SUM(purchased) AS purchases,
       ROUND(100.0 * AVG(purchased), 1)                              AS conversion_pct,
       ROUND(AVG(CASE WHEN purchased = 1 THEN order_value END), 0)   AS avg_order_value,
       ROUND(AVG(order_value), 0)                                    AS revenue_per_user
FROM ab_test
GROUP BY variant;
