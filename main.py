from datetime import date
from pathlib import Path

import pandas as pd

from src.checks import coupon_breaks, static_check
from src.pnl import run_pnl

PREV = date(2026, 11, 13)   # Friday
TODAY = date(2026, 11, 16)  # Monday


def load_bonds(path):
    bonds = pd.read_csv(path)
    for col in ["issue_date", "maturity_date", "call_date"]:
        bonds[col] = pd.to_datetime(bonds[col]).dt.date
    return bonds


# 1. Load the data
system = load_bonds("data/bonds_static_system.csv")
bloomberg = load_bonds("data/bonds_static_bloomberg.csv")
positions = pd.read_csv("data/positions.csv")
prices = pd.read_csv("data/prices.csv")
fx = pd.read_csv("data/fx_rates.csv")
fixings = dict(pd.read_csv("data/fixings.csv").values)
funding = pd.read_csv("data/funding_rates.csv")
received = pd.read_csv("data/coupon_cash_received.csv")
received["pay_date"] = pd.to_datetime(received["pay_date"]).dt.date
estimates = pd.read_csv("data/trader_estimates.csv")

# 2. Daily PnL and expected coupons
pnl, expected = run_pnl(system, positions, prices, fx, fixings, funding, PREV, TODAY)

# 3. Controls
static_breaks = static_check(system, bloomberg)
cpn_breaks = coupon_breaks(expected, received)
called = positions.merge(system, on="bond_id")
called = called[called["call_date"].notna() & (called["call_date"] <= TODAY)]

# 4. Official PnL by book vs trader estimate
by_book = pnl.groupby("book")[["price", "carry", "fx", "funding", "total"]].sum().reset_index()
by_book = by_book.merge(estimates, on="book")
by_book["difference"] = by_book["total"] - by_book["estimated_pnl_cad"]
by_book["flag"] = by_book["difference"].abs().gt(10_000).map({True: "Investigate", False: "OK"})

# 5. Show the results
print(f"Daily PnL {PREV} to {TODAY} (CAD)\n")
print(by_book.to_string(index=False))
print("\nStatic data breaks (system vs Bloomberg):")
print(static_breaks.to_string(index=False))
print("\nCoupon breaks (expected vs received):")
print(cpn_breaks.to_string(index=False))
print("\nCalled bonds still open:")
print(called[["book", "bond_id", "call_date", "face"]].to_string(index=False))

# 6. Save the report
Path("output").mkdir(exist_ok=True)
report = f"output/daily_report_{TODAY}.xlsx"
with pd.ExcelWriter(report) as xl:
    by_book.to_excel(xl, sheet_name="PnL by book", index=False)
    pnl.to_excel(xl, sheet_name="PnL by bond", index=False)
    static_breaks.to_excel(xl, sheet_name="Static breaks", index=False)
    cpn_breaks.to_excel(xl, sheet_name="Coupon breaks", index=False)
    called.to_excel(xl, sheet_name="Called bonds", index=False)
print(f"\nSaved {report}")