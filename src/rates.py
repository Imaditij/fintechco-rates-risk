"""Fetch public rates data from FRED (no API key needed)."""
from __future__ import annotations

import io

import pandas as pd
import requests

FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"


class FredError(RuntimeError):
    """Raised when FRED data can't be fetched or parsed."""


def fetch_series(series_id: str, session: requests.Session | None = None, timeout: float = 15.0) -> pd.Series:
    """Return a FRED series as a float Series indexed by date.

    All network access goes through this function so tests can mock it.
    """
    http = session or requests.Session()
    try:
        resp = http.get(FRED_CSV_URL.format(series_id=series_id), timeout=timeout)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise FredError(f"Could not fetch {series_id} from FRED: {exc}") from exc
    return parse_fred_csv(resp.text, series_id)


def parse_fred_csv(text: str, series_id: str) -> pd.Series:
    df = pd.read_csv(io.StringIO(text))
    if df.empty or df.shape[1] < 2:
        raise FredError(f"No data returned for {series_id}")
    date_col, value_col = df.columns[0], df.columns[1]
    values = pd.to_numeric(df[value_col], errors="coerce")  # FRED uses "." for missing
    series = pd.Series(values.values, index=pd.to_datetime(df[date_col]), name=series_id).dropna()
    if series.empty:
        raise FredError(f"All values missing for {series_id}")
    return series


def latest_value(series: pd.Series) -> float:
    return float(series.iloc[-1])
