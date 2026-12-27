from datetime import date


def days_30_360(start: date, end: date) -> int:
    """US 30/360: every month counts as 30 days, the year as 360."""
    d1 = min(start.day, 30)
    d2 = end.day
    if d1 == 30 and d2 == 31:
        d2 = 30
    return (end.year - start.year) * 360 + (end.month - start.month) * 30 + (d2 - d1)


def accrued_interest(face, annual_rate, freq, day_count, prev_coupon, next_coupon, as_of):
    """Interest earned since the last coupon. annual_rate is a decimal: 4.5% is 0.045."""
    days = (as_of - prev_coupon).days
    if day_count == "ACT/ACT":
        period_days = (next_coupon - prev_coupon).days
        return face * annual_rate / freq * days / period_days
    if day_count == "ACT/365":
        return face * annual_rate * days / 365
    if day_count == "ACT/360":
        return face * annual_rate * days / 360
    if day_count == "30/360":
        return face * annual_rate * days_30_360(prev_coupon, as_of) / 360
    raise ValueError(f"Unknown day count: {day_count}")


def coupon_amount(face, annual_rate, freq, day_count, period_start, period_end):
    """Cash paid on one coupon date."""
    if day_count == "ACT/360":
        return face * annual_rate * (period_end - period_start).days / 360
    return face * annual_rate / freq