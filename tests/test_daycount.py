from datetime import date

import pytest

from src.daycount import accrued_interest, days_30_360


def test_act_act_accrued():
    # USD 10M, 4% semi-annual, 60 days into a 182-day period
    ai = accrued_interest(10_000_000, 0.04, 2, "ACT/ACT",
                          date(2026, 1, 1), date(2026, 7, 2), date(2026, 3, 2))
    assert ai == pytest.approx(65_934.07, abs=0.01)


def test_30_360_accrued():
    # USD 10M, 5%, last coupon 15 Jan, settles 20 Mar: 65 days on 30/360
    assert days_30_360(date(2026, 1, 15), date(2026, 3, 20)) == 65
    ai = accrued_interest(10_000_000, 0.05, 2, "30/360",
                          date(2026, 1, 15), date(2026, 7, 15), date(2026, 3, 20))
    assert ai == pytest.approx(90_277.78, abs=0.01)


def test_act_365_one_day():
    # CAD 50M, 3.5%: one day of accrual is about CAD 4,795
    ai = accrued_interest(50_000_000, 0.035, 2, "ACT/365",
                          date(2026, 6, 1), date(2026, 12, 1), date(2026, 6, 2))
    assert ai == pytest.approx(4_794.52, abs=0.01)