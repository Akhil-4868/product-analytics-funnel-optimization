-- Day-N retention = users active EXACTLY N days after signup / all users in the group.

-- 1. Overall
WITH active_days AS (
  SELECT DISTINCT e.user_id,
         CAST(julianday(DATE(e.event_time)) - julianday(u.signup_date) AS INTEGER) AS day_no
  FROM events e JOIN users u USING (user_id)
)
SELECT 'All' AS grp, COUNT(DISTINCT u.user_id) AS users,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 1  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d1_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 7  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d7_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 30 THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d30_pct
FROM users u LEFT JOIN active_days a USING (user_id)
GROUP BY grp;

-- 2. By monthly signup cohort
WITH active_days AS (
  SELECT DISTINCT e.user_id,
         CAST(julianday(DATE(e.event_time)) - julianday(u.signup_date) AS INTEGER) AS day_no
  FROM events e JOIN users u USING (user_id)
)
SELECT strftime('%Y-%m', u.signup_date) AS cohort, COUNT(DISTINCT u.user_id) AS users,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 1  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d1_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 7  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d7_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 30 THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d30_pct
FROM users u LEFT JOIN active_days a USING (user_id)
GROUP BY cohort;

-- 3. By acquisition channel
WITH active_days AS (
  SELECT DISTINCT e.user_id,
         CAST(julianday(DATE(e.event_time)) - julianday(u.signup_date) AS INTEGER) AS day_no
  FROM events e JOIN users u USING (user_id)
)
SELECT u.channel AS channel_name, COUNT(DISTINCT u.user_id) AS users,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 1  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d1_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 7  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d7_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 30 THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d30_pct
FROM users u LEFT JOIN active_days a USING (user_id)
GROUP BY channel_name;

-- 4. By device
WITH active_days AS (
  SELECT DISTINCT e.user_id,
         CAST(julianday(DATE(e.event_time)) - julianday(u.signup_date) AS INTEGER) AS day_no
  FROM events e JOIN users u USING (user_id)
)
SELECT u.device AS device_name, COUNT(DISTINCT u.user_id) AS users,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 1  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d1_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 7  THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d7_pct,
       ROUND(100.0 * COUNT(DISTINCT CASE WHEN day_no = 30 THEN u.user_id END) / COUNT(DISTINCT u.user_id), 1) AS d30_pct
FROM users u LEFT JOIN active_days a USING (user_id)
GROUP BY device_name;
