import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from ab_test import sample_size, two_proportion_ztest  # noqa: E402
from run_sql import run  # noqa: E402


def sql(file, n):
    return run(ROOT / "sql" / file)[n]


def test_no_data_quality_problems():
    assert (sql("01_data_quality.sql", 1).iloc[0] == 0).all()


def test_funnel_only_goes_down():
    assert sql("02_funnel.sql", 0).users.is_monotonic_decreasing


def test_device_purchases_match_funnel():
    assert sql("02_funnel.sql", 1).purchases.sum() == sql("02_funnel.sql", 0).users.iloc[-1]


def test_cohorts_cover_every_user():
    assert sql("03_retention_cohorts.sql", 1).users.sum() == sql("03_retention_cohorts.sql", 0).users[0]


def test_equal_groups_show_no_effect():
    r = two_proportion_ztest(50, 100, 50, 100)
    assert r["z"] == 0 and r["p_value"] == pytest.approx(1)


def test_smaller_effect_needs_more_users():
    assert sample_size(.46, .48) > sample_size(.46, .51)
