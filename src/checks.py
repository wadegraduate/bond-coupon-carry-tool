import pandas as pd

FIELDS = ["coupon_rate", "float_spread", "freq", "day_count", "maturity_date", "call_date"]


def static_check(system, bloomberg):
    """List every field where our system's bond data differs from Bloomberg."""
    both = system.merge(bloomberg, on="bond_id", suffixes=("_system", "_bloomberg"))
    breaks = []
    for _, b in both.iterrows():
        for f in FIELDS:
            ours, ref = b[f + "_system"], b[f + "_bloomberg"]
            if pd.isna(ours) and pd.isna(ref):
                continue
            if ours != ref:
                breaks.append({"bond_id": b["bond_id"], "field": f, "system": ours, "bloomberg": ref})
    return pd.DataFrame(breaks)


def coupon_breaks(expected, received):
    """Expected coupon cash vs cash received. Keeps only the ones that don't match."""
    df = expected.merge(received, on=["book", "bond_id", "pay_date"], how="outer")
    df = df.fillna({"expected_amount": 0, "amount_received": 0})
    df["difference"] = (df["amount_received"] - df["expected_amount"]).round(2)
    return df[df["difference"].abs() > 1]