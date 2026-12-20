"""Draw every chart used in the README:  python src/charts.py"""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ab_test import two_proportion_ztest
from run_sql import run

ROOT = Path(__file__).resolve().parent.parent
BLUE, LIGHT, INK, MUTED, GRID = "#2a78d6", "#b7d3f6", "#1f1f1e", "#6b6a66", "#e6e5e0"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.titlelocation": "left",
                     "axes.titleweight": "bold", "axes.titlesize": 11, "axes.axisbelow": True})


def sql(file, n):
    return run(ROOT / "sql" / file)[n]


def funnel(ax):
    d = sql("02_funnel.sql", 0)
    names = d.event_name.str.replace("_", " ").str.capitalize()
    ax.barh(names, d.users, color=BLUE, height=.62)
    for i, r in enumerate(d.itertuples()):
        step = "" if i == 0 else f"  ({r.step_conv_pct}% of previous step)"
        ax.text(r.users + 120, i, f"{r.users:,}{step}", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 15500)
    ax.set_xticks([])
    ax.tick_params(length=0)
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Only 12.2% of users reach purchase")


def checkout_by_device(ax):
    d = sql("02_funnel.sql", 1)
    bars = ax.bar(d.device, d.checkout_conv_pct, color=BLUE, width=.45)
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.set_ylim(0, 80)
    ax.set_yticks([])
    ax.tick_params(length=0)
    ax.set_title("Mobile loses far more users at checkout")
    ax.set_xlabel("Checkout to purchase conversion")


def daily_retention():
    users = pd.read_csv(ROOT / "data/users.csv", parse_dates=["signup_date"])
    ev = pd.read_csv(ROOT / "data/events.csv", parse_dates=["event_time"]).merge(users, on="user_id")
    ev["day"] = (ev.event_time.dt.normalize() - ev.signup_date).dt.days
    size = users.groupby("channel").size()
    back = ev.groupby(["channel", "day"]).user_id.nunique().unstack(0)
    return 100 * back / size


def retention_curve(ax):
    d = daily_retention().loc[1:30]
    for ch, c in [("Referral", BLUE), ("Organic", "#1baf7a"), ("Paid Ads", "#eda100")]:
        ax.plot(d.index, d[ch], color=c, lw=2, label=ch)
    ax.legend(frameon=False)
    ax.grid(axis="y", color=GRID)
    ax.set_ylim(0)
    ax.set_xticks([1, 7, 14, 21, 30])
    ax.set_title("Paid ads users come back the least")
    ax.set_xlabel("Days after signup")
    ax.set_ylabel("Users active that day (%)")


def cohort_heatmap(ax):
    d = sql("03_retention_cohorts.sql", 1).set_index("cohort")[["d1_pct", "d7_pct", "d30_pct"]]
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("b", ["#eaf2fd", BLUE])
    ax.imshow(d, cmap=cmap, aspect="auto", vmin=0, vmax=40)
    for (i, j), v in np.ndenumerate(d.to_numpy()):
        ax.text(j, i, f"{v}%", ha="center", va="center", color="white" if v > 28 else INK)
    ax.set_xticks(range(3), ["Day 1", "Day 7", "Day 30"])
    ax.set_yticks(range(len(d)), d.index)
    ax.tick_params(length=0)
    ax.spines["bottom"].set_visible(False)
    ax.set_title("Retention is stable across signup months")


def ab_result(ax):
    d = sql("04_ab_test.sql", 0)
    r = two_proportion_ztest(*d.loc[0, ["purchases", "users"]], *d.loc[1, ["purchases", "users"]])
    p = d.purchases / d.users
    err = 100 * 1.96 * np.sqrt(p * (1 - p) / d.users)
    ax.bar(["A: 3-step checkout", "B: one-page checkout"], 100 * p, yerr=err, color=[LIGHT, BLUE], width=.5,
           error_kw=dict(ecolor=INK, capsize=5, lw=1.2))
    for i, v in enumerate(p):
        ax.text(i, 100 * v / 2, f"{100 * v:.1f}%", ha="center", weight="bold", color=[INK, "white"][i])
    ax.set_ylim(0, 62)
    ax.set_yticks([])
    ax.tick_params(length=0)
    ax.set_title(f"Simulated test: +{100 * r['diff']:.1f} points, p = {r['p_value']:.4f}")
    ax.set_xlabel("Bars show conversion with 95% confidence intervals")


CHARTS = {"funnel": funnel, "checkout_by_device": checkout_by_device, "retention_curve": retention_curve,
          "cohort_heatmap": cohort_heatmap, "ab_result": ab_result}


def dashboard():
    fig = plt.figure(figsize=(14, 9.2))
    grid = fig.add_gridspec(3, 2, height_ratios=[.28, 1, 1], hspace=.5, wspace=.25)
    head = fig.add_subplot(grid[0, :])
    head.axis("off")
    r = sql("03_retention_cohorts.sql", 0).iloc[0]
    f = sql("02_funnel.sql", 0)
    cards = [(f"{f.users[0]:,}", "Users"), (f"{f.overall_conv_pct.iloc[-1]}%", "Overall conversion"),
             (f"{r.d1_pct}%", "Day 1 retention"), (f"{r.d7_pct}%", "Day 7 retention"), (f"{r.d30_pct}%", "Day 30 retention")]
    for i, (v, t) in enumerate(cards):
        head.text(i / 5, .55, v, fontsize=21, weight="bold", transform=head.transAxes)
        head.text(i / 5, .1, t, color=MUTED, transform=head.transAxes)
    for i, g in enumerate([funnel, checkout_by_device, retention_curve, ab_result]):
        g(fig.add_subplot(grid[1 + i // 2, i % 2]))
    fig.suptitle("Product funnel, retention and A/B test (synthetic data)", x=.125, ha="left", fontsize=15, weight="bold", y=.955)
    return fig


if __name__ == "__main__":
    matplotlib.use("Agg")
    (ROOT / "images").mkdir(exist_ok=True)
    for name, f in CHARTS.items():
        fig, ax = plt.subplots(figsize=(7.5, 4.2))
        f(ax)
        fig.savefig(ROOT / "images" / f"{name}.png", dpi=130, bbox_inches="tight")
    dashboard().savefig(ROOT / "images" / "dashboard.png", dpi=110, bbox_inches="tight")
