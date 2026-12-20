"""Create the synthetic ShopEasy dataset (no real users).

Run from the project root:  python src/generate_data.py
The seed is fixed, so every run gives the same files.
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)
rng = np.random.default_rng(42)
N = 12000

users = pd.DataFrame({
    "user_id": np.arange(1, N + 1),
    "signup_date": pd.to_datetime("2025-07-01") + pd.to_timedelta(rng.integers(0, 92, N), unit="D"),
    "device": rng.choice(["Mobile", "Desktop"], N, p=[.7, .3]),
    "channel": rng.choice(["Organic", "Paid Ads", "Referral"], N, p=[.45, .40, .15]),
})

rows = []
for u, d, dev, ch in users.itertuples(index=False):
    # signup-day session: walk down the funnel until the user stops
    t = d + pd.Timedelta(minutes=int(rng.integers(480, 1320)))
    rows.append((u, "app_open", t))
    steps = [("view_product", .80), ("add_to_cart", .42), ("start_checkout", .68),
             ("purchase", .46 if dev == "Mobile" else .68)]
    for name, p in steps:
        if rng.random() > p:
            break
        t += pd.Timedelta(minutes=int(rng.integers(1, 8)))
        rows.append((u, name, t))
    # later visits: the chance of returning falls with each day
    base = {"Organic": 1.0, "Paid Ads": .65, "Referral": 1.25}[ch]
    for day in range(1, 31):
        if rng.random() < min(.9, base * .40 * day ** -0.42):
            rows.append((u, "app_open", d + pd.Timedelta(days=day, minutes=int(rng.integers(480, 1320)))))
events = pd.DataFrame(rows, columns=["user_id", "event_name", "event_time"])

# Simulated A/B test: A = old 3-step checkout, B = one-page checkout (mobile users).
# The conversion counts are SET HERE (878 and 977 of 1,900), so the uplift is an
# assumption of the simulation. The project shows how to analyse a test, not a real effect.
n = 1900
ab = pd.DataFrame({"user_id": np.arange(20001, 20001 + 2 * n), "variant": ["A"] * n + ["B"] * n})
ab["purchased"] = np.r_[np.arange(n) < 878, np.arange(n) < 977].astype(int)
ab["order_value"] = np.where(ab.purchased == 1, rng.gamma(4, 300, 2 * n).round(0), 0)

users["signup_date"] = users.signup_date.dt.strftime("%Y-%m-%d")
events["event_time"] = events.event_time.dt.strftime("%Y-%m-%d %H:%M:%S")

with sqlite3.connect(DATA / "product.db") as con:
    for name, df in [("users", users), ("events", events), ("ab_test", ab)]:
        df.to_csv(DATA / f"{name}.csv", index=False)
        df.to_sql(name, con, index=False, if_exists="replace")
print(f"users {len(users):,} | events {len(events):,} | ab_test {len(ab):,}")
