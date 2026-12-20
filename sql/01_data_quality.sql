-- 1. Row counts
SELECT 'users' AS table_name, COUNT(*) AS n_rows FROM users
UNION ALL SELECT 'events', COUNT(*) FROM events
UNION ALL SELECT 'ab_test', COUNT(*) FROM ab_test;

-- 2. Problems that must all be zero
SELECT (SELECT COUNT(*) - COUNT(DISTINCT user_id) FROM users)                    AS duplicate_users,
       (SELECT COUNT(*) FROM events e LEFT JOIN users u USING (user_id)
         WHERE u.user_id IS NULL)                                                AS orphan_events,
       (SELECT COUNT(*) FROM events e JOIN users u USING (user_id)
         WHERE DATE(e.event_time) < u.signup_date)                               AS events_before_signup,
       (SELECT COUNT(*) FROM ab_test WHERE purchased = 0 AND order_value > 0)    AS value_without_purchase;
