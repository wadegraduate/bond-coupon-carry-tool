# Bond Coupon and Carry Control

A small Python tool that runs the daily checks a Product Control analyst performs on a fixed income book: daily PnL by bucket, bond static data checked against Bloomberg, expected coupons matched to cash received, called bonds still open, and official PnL compared with trader estimates.

All data is synthetic. Bonds, positions, prices and rates are made up for demonstration.

## What it does

| Step | Check | Result |
| --- | --- | --- |
| 1 | Daily PnL per bond in CAD, split into price, carry, FX and funding | PnL by bond and by book |
| 2 | Coupon rate, spread, frequency, day count and dates vs a Bloomberg reference file | Static data breaks |
| 3 | Coupons the system expects vs cash actually received | Coupon breaks |
| 4 | Positions in bonds that have already been called | Called bonds still open |
| 5 | Official PnL vs trader estimates, flagged above CAD 10,000 | Books to investigate |

The book holds Canadian, US, UK and German government bonds, a SOFR floating rate note and a callable US corporate bond, using ACT/ACT, ACT/365, ACT/360 and 30/360 day counts.

## Results (Friday 13 Nov to Monday 16 Nov 2026)

- **Static data break:** the US Treasury is booked at a 4.25% coupon, but Bloomberg shows 4.50%.
- **Coupon breaks:** USD 25,000 more cash than expected on the Treasury (caused by the static break), and the FRN coupon of USD 122,667 not received.
- **Called bond:** the callable corporate bond was called on 1 Nov but is still open and accruing.
- **Trader estimate:** the CREDIT book is CAD 171,468 below the trader's estimate. That matches the FRN coupon in CAD (USD 122,667 × 1.3980), so the trader likely counted the coupon as income without the offsetting drop in accrued interest.

## How the PnL is split

For each position, Friday to Monday:

- **Price** = change in clean price × face ÷ 100
- **Carry** = change in accrued interest + coupons paid
- **FX** = Friday's value × change in the FX rate to CAD
- **Funding** = Friday's value × funding rate × days ÷ 365 (longs pay, shorts receive)

On a Monday, carry and funding cover 3 days.

## How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py      # prints results and saves output/daily_report_2026-11-16.xlsx
pytest              # checks accrued interest and coupon dates against hand calculations
```

## Files

```text
data/            9 synthetic input files
src/
  daycount.py    accrued interest and coupon amounts by day count
  schedule.py    coupon dates and weekend payment rule
  pnl.py         daily PnL: price, carry, FX, funding
  checks.py      Bloomberg static check and coupon breaks
main.py          runs everything and saves the Excel report
tests/           tests against worked examples
```

## Simplifications

- Weekends only; no holiday calendars
- Accrued interest to the business date, not a settlement date
- One SOFR fixing for the whole FRN period instead of a compounded rate