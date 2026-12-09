import pandas as pd
import pytest

from src.risk import apply_shock, monthly_payment, reprice, stress_summary


@pytest.fixture
def loans():
    return pd.DataFrame(
        {
            "loan_id": ["F1", "X1"],
            "product": ["home", "home"],
            "region": ["West", "West"],
            "credit_band": ["A", "A"],
            "rate_type": ["floating", "fixed"],
            "spread_bps": [200, 200],
            "current_rate_pct": [6.0, 6.0],
            "balance_usd": [300_000.0, 300_000.0],
            "remaining_term_months": [360, 360],
            "monthly_income_usd": [10_000.0, 10_000.0],
        }
    )


def test_monthly_payment_known_value():
    # 300k over 30 years at 6% is about 1,798.65 a month
    assert monthly_payment(300_000, 6.0, 360) == pytest.approx(1798.65, abs=0.01)


def test_monthly_payment_zero_rate():
    assert monthly_payment(1200, 0.0, 12) == pytest.approx(100.0)


def test_reprice_moves_floating_only(loans):
    out = reprice(loans, benchmark_rate_pct=3.0)
    assert out.loc[0, "current_rate_pct"] == pytest.approx(5.0)  # 3.0 + 200bps
    assert out.loc[1, "current_rate_pct"] == pytest.approx(6.0)  # fixed: unchanged


def test_shock_raises_floating_payment(loans):
    out = apply_shock(loans, shock_bps=200)
    assert out.loc[0, "payment_change_pct"] > 0


def test_shock_leaves_fixed_payment_unchanged(loans):
    # A fixed-rate customer's payment must not change when the Fed moves.
    out = apply_shock(loans, shock_bps=200)
    assert out.loc[1, "payment_change_pct"] == pytest.approx(0.0)


def test_stress_summary_counts(loans):
    out = stress_summary(apply_shock(loans, 100))
    assert int(out.loc["home", "loans"]) == 2
