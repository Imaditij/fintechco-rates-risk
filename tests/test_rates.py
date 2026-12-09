from unittest.mock import MagicMock

import pytest
import requests

from src.rates import FredError, fetch_series, latest_value, parse_fred_csv

SAMPLE = "observation_date,FEDFUNDS\n2026-09-01,4.33\n2026-10-01,.\n2026-11-01,4.08\n"


def test_parse_skips_missing_values():
    s = parse_fred_csv(SAMPLE, "FEDFUNDS")
    assert len(s) == 2
    assert latest_value(s) == pytest.approx(4.08)


def test_parse_empty_raises():
    with pytest.raises(FredError):
        parse_fred_csv("observation_date,FEDFUNDS\n", "FEDFUNDS")


def test_fetch_wraps_network_errors():
    session = MagicMock()
    session.get.side_effect = requests.ConnectionError("down")
    with pytest.raises(FredError):
        fetch_series("FEDFUNDS", session=session)


def test_fetch_parses_response():
    session = MagicMock()
    session.get.return_value.text = SAMPLE
    session.get.return_value.raise_for_status.return_value = None
    s = fetch_series("FEDFUNDS", session=session)
    assert s.name == "FEDFUNDS"
