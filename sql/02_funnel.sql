-- 1. Funnel: unique users at each step, step conversion and overall conversion
WITH steps AS (
  SELECT event_name, COUNT(DISTINCT user_id) AS users,
         CASE event_name WHEN 'app_open' THEN 1 WHEN 'view_product' THEN 2
              WHEN 'add_to_cart' THEN 3 WHEN 'start_checkout' THEN 4 ELSE 5 END AS step
  FROM events
  GROUP BY event_name
)
SELECT step, event_name, users,
       ROUND(100.0 * users / LAG(users) OVER (ORDER BY step), 1)         AS step_conv_pct,
       ROUND(100.0 * users / FIRST_VALUE(users) OVER (ORDER BY step), 1) AS overall_conv_pct
FROM steps
ORDER BY step;

-- 2. Checkout to purchase by device
WITH flags AS (
  SELECT user_id,
         MAX(CASE WHEN event_name = 'start_checkout' THEN 1 ELSE 0 END) AS checkout,
         MAX(CASE WHEN event_name = 'purchase'       THEN 1 ELSE 0 END) AS bought
  FROM events
  GROUP BY user_id
)
SELECT u.device, COUNT(*) AS users, SUM(checkout) AS checkouts, SUM(bought) AS purchases,
       ROUND(100.0 * SUM(bought) / SUM(checkout), 1) AS checkout_conv_pct,
       ROUND(100.0 * SUM(bought) / COUNT(*), 1)      AS overall_conv_pct
FROM flags JOIN users u USING (user_id)
GROUP BY u.device;

-- 3. Conversion by acquisition channel
WITH flags AS (
  SELECT user_id, MAX(CASE WHEN event_name = 'purchase' THEN 1 ELSE 0 END) AS bought
  FROM events
  GROUP BY user_id
)
SELECT u.channel, COUNT(*) AS users, SUM(bought) AS purchases,
       ROUND(100.0 * SUM(bought) / COUNT(*), 1) AS overall_conv_pct
FROM flags JOIN users u USING (user_id)
GROUP BY u.channel
ORDER BY overall_conv_pct DESC;
