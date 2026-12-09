"""Generate FinTechCo's synthetic loan book.

Fixed seed, so the file is identical on every run. No real customer data.
Run: python data/generate_loan_book.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_LOANS = 1000
OUT = Path(__file__).parent / "loan_book.csv"

PRODUCTS = {
    # product: (share, balance range USD, term range months, floating share, spread bps range)
    "home": (0.45, (150_000, 650_000), (120, 360), 0.55, (150, 300)),
    "auto": (0.25, (12_000, 60_000), (24, 72), 0.10, (300, 550)),
    "personal": (0.30, (3_000, 40_000), (12, 60), 0.35, (600, 1100)),
}
REGIONS = ["Northeast", "Midwest", "South", "West"]
CREDIT_BANDS = ["A", "B", "C", "D"]
BASE_RATE_PCT = 4.33  # Fed funds level the book was originated against


def generate(seed: int = SEED, n: int = N_LOANS) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    names = list(PRODUCTS)
    shares = [PRODUCTS[p][0] for p in names]
    product = rng.choice(names, size=n, p=shares)

    rows = []
    for i, p in enumerate(product):
        _, (bmin, bmax), (tmin, tmax), float_share, (smin, smax) = PRODUCTS[p]
        rate_type = "floating" if rng.random() < float_share else "fixed"
        spread_bps = int(rng.integers(smin, smax + 1))
        band = rng.choice(CREDIT_BANDS, p=[0.35, 0.35, 0.2, 0.1])
        band_adj = {"A": 0, "B": 50, "C": 120, "D": 220}[band]
        rate_pct = round(BASE_RATE_PCT + (spread_bps + band_adj) / 100, 3)
        balance = float(rng.uniform(bmin, bmax))
        term = int(rng.integers(tmin, tmax + 1))
        r = rate_pct / 100 / 12
        payment = balance * r / (1 - (1 + r) ** -term)
        # Underwritten at 15-39% payment-to-income; weaker bands sit closer to the limit.
        pti = rng.uniform(0.15, 0.30) + {"A": 0.0, "B": 0.03, "C": 0.06, "D": 0.09}[band]
        rows.append(
            {
                "loan_id": f"L{i + 1:05d}",
                "product": p,
                "region": rng.choice(REGIONS),
                "credit_band": band,
                "rate_type": rate_type,
                "spread_bps": spread_bps + band_adj,
                "current_rate_pct": rate_pct,
                "balance_usd": round(balance, 2),
                "remaining_term_months": term,
                "monthly_income_usd": round(payment / pti, 2),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    df = generate()
    df.to_csv(OUT, index=False)
    print(f"Wrote {len(df)} loans to {OUT}")
