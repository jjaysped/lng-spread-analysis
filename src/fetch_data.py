"""Fetch LNG-relevant price series.

Sources:
    - Henry Hub spot (USD/MMBtu): FRED series DHHNGSP (public CSV, no key needed).
    - TTF front-month futures (EUR/MWh): Yahoo Finance ticker `TTF=F`.
    - EUR/USD FX: FRED series DEXUSEU (USD per 1 EUR).
    - JKM (USD/MMBtu): no reliable free feed. Drop a CSV at data/jkm_prices.csv
      with columns [date, jkm_usd_mmbtu]. See README for sourcing.
"""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}"


def _fred(series: str) -> pd.Series:
    r = requests.get(FRED_CSV.format(series=series), timeout=30)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df.dropna().set_index("date")["value"]


def fetch_henry_hub() -> pd.Series:
    """Henry Hub daily spot, USD/MMBtu."""
    return _fred("DHHNGSP").rename("henry_hub_usd_mmbtu")


def fetch_eurusd() -> pd.Series:
    """USD per 1 EUR, daily."""
    return _fred("DEXUSEU").rename("eurusd")


def fetch_ttf(start: str = "2019-01-01") -> pd.Series:
    """TTF front-month futures. Yahoo returns EUR/MWh."""
    df = yf.download("TTF=F", start=start, progress=False, auto_adjust=False)
    if df.empty:
        raise RuntimeError("Yahoo returned no TTF data — try again or use a CSV fallback.")
    close = df["Close"].squeeze()
    close.name = "ttf_eur_mwh"
    return close


def load_jkm() -> pd.Series:
    """Load JKM from local CSV. See README for sourcing options."""
    path = DATA_DIR / "jkm_prices.csv"
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {path}. See README §Data — JKM for how to populate it."
        )
    df = pd.read_csv(path, parse_dates=["date"])
    return df.set_index("date")["jkm_usd_mmbtu"].sort_index()


def ttf_to_usd_mmbtu(ttf_eur_mwh: pd.Series, eurusd: pd.Series) -> pd.Series:
    """Convert TTF EUR/MWh -> USD/MMBtu. 1 MWh = 3.412 MMBtu."""
    fx = eurusd.reindex(ttf_eur_mwh.index).ffill()
    return (ttf_eur_mwh * fx / 3.412).rename("ttf_usd_mmbtu")


def build_panel(start: str = "2019-01-01") -> pd.DataFrame:
    """Return daily panel with all three benchmarks in USD/MMBtu."""
    hh = fetch_henry_hub()
    ttf_raw = fetch_ttf(start=start)
    fx = fetch_eurusd()
    ttf = ttf_to_usd_mmbtu(ttf_raw, fx)
    try:
        jkm = load_jkm()
    except FileNotFoundError as e:
        print(f"[warn] {e}\n[warn] Continuing without JKM.")
        jkm = pd.Series(dtype=float, name="jkm_usd_mmbtu")

    panel = pd.concat([hh, ttf, jkm.rename("jkm_usd_mmbtu")], axis=1)
    panel = panel.loc[start:].sort_index()
    return panel


if __name__ == "__main__":
    df = build_panel()
    print(df.tail())
    out = DATA_DIR / "panel.csv"
    df.to_csv(out)
    print(f"Saved {out}")
