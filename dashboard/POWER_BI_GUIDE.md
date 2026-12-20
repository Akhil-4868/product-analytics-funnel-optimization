# Power BI build guide

1. **Get data > Text/CSV:** load `data/users.csv`, `data/events.csv` and `data/ab_test.csv`.
2. **Model view:** relate `users[user_id]` (1) to `events[user_id]` (many). Keep `ab_test` separate.
3. In `events`, add this calculated column:

```DAX
Day No = DATEDIFF(RELATED(users[signup_date]), DATEVALUE(events[event_time]), DAY)
```

4. Add the measures:

```DAX
Users = DISTINCTCOUNT(users[user_id])
Buyers = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "purchase")
Checkouts = CALCULATE(DISTINCTCOUNT(events[user_id]), events[event_name] = "start_checkout")
Conversion % = DIVIDE([Buyers], [Users])
Checkout Conversion % = DIVIDE([Buyers], [Checkouts])
D1 % = DIVIDE(CALCULATE(DISTINCTCOUNT(events[user_id]), events[Day No] = 1), [Users])
D7 % = DIVIDE(CALCULATE(DISTINCTCOUNT(events[user_id]), events[Day No] = 7), [Users])
D30 % = DIVIDE(CALCULATE(DISTINCTCOUNT(events[user_id]), events[Day No] = 30), [Users])
Test Conversion % = AVERAGE(ab_test[purchased])
```

5. Visuals: cards (Users, Conversion %, D1 %, D7 %, D30 %), a funnel chart (`event_name` by distinct `user_id`), a column chart (Checkout Conversion % by `device`), a matrix (retention by `channel`), and a column chart (Test Conversion % by `variant`). Add slicers for `device` and `channel`.

**Check the cards:** 12,000 users, 12.2% conversion, 35.6% / 15.6% / 8.5% retention.
