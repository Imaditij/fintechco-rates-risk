"""Interest-rate risk on the loan book.

Floating loans reprice as benchmark rate + spread. Fixed loans never reprice.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

STRETCH_THRESHOLD = 0.40  # payment above 40% of monthly income = stretched borrower


def monthly_payment(balance: pd.Series | float, annual_rate_pct: pd.Series | float, months: pd.Series | int):
    """Standard amortising payment. Rates are in percent (5.0 means 5%)."""
    r = np.asarray(annual_rate_pct, dtype=float) / 100 / 12
    n = np.asarray(months, dtype=float)
    b = np.asarray(balance, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        pay = np.where(r == 0, b / n, b * r / (1 - (1 + r) ** -n))
    return pay


def reprice(loans: pd.DataFrame, benchmark_rate_pct: float) -> pd.DataFrame:
    """Set each loan's rate at today's benchmark. Fixed loans keep their rate."""
    out = loans.copy()
    floating = out["rate_type"] == "floating"
    out.loc[floating, "current_rate_pct"] = benchmark_rate_pct + out.loc[floating, "spread_bps"] / 100
    return out


def apply_shock(loans: pd.DataFrame, shock_bps: int) -> pd.DataFrame:
    """Rate shock scenario: benchmark moves by shock_bps."""
    out = loans.copy()
    out["shocked_rate_pct"] = out["current_rate_pct"] + shock_bps / 100
    out["payment_now"] = monthly_payment(out["balance_usd"], out["current_rate_pct"], out["remaining_term_months"])
    out["payment_shocked"] = monthly_payment(out["balance_usd"], out["shocked_rate_pct"], out["remaining_term_months"])
    out["payment_change_pct"] = (out["payment_shocked"] / out["payment_now"] - 1) * 100
    out["stretched"] = out["payment_shocked"] / out["monthly_income_usd"] > STRETCH_THRESHOLD
    return out


def stress_summary(shocked: pd.DataFrame, by: str = "product") -> pd.DataFrame:
    return (
        shocked.groupby(by)
        .agg(
            loans=("loan_id", "count"),
            balance_usd=("balance_usd", "sum"),
            avg_payment_change_pct=("payment_change_pct", "mean"),
            stretched_borrowers=("stretched", "sum"),
        )
        .round(2)
    )
