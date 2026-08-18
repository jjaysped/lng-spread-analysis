"""Regional spread calculations, all in USD/MMBtu."""
from __future__ import annotations

import pandas as pd


def compute_spreads(panel: pd.DataFrame) -> pd.DataFrame:
    """Return the three headline geographic spreads.

    - jkm_ttf: Asian premium over Europe.
    - ttf_hh:  European premium over US Henry Hub (the classic US-export arb).
    - jkm_hh:  Asian premium over US Henry Hub.
    """
    out = pd.DataFrame(index=panel.index)
    if {"jkm_usd_mmbtu", "ttf_usd_mmbtu"}.issubset(panel.columns):
        out["jkm_ttf"] = panel["jkm_usd_mmbtu"] - panel["ttf_usd_mmbtu"]
    if {"ttf_usd_mmbtu", "henry_hub_usd_mmbtu"}.issubset(panel.columns):
        out["ttf_hh"] = panel["ttf_usd_mmbtu"] - panel["henry_hub_usd_mmbtu"]
    if {"jkm_usd_mmbtu", "henry_hub_usd_mmbtu"}.issubset(panel.columns):
        out["jkm_hh"] = panel["jkm_usd_mmbtu"] - panel["henry_hub_usd_mmbtu"]
    return out.dropna(how="all")


def rolling_zscore(s: pd.Series, window: int = 252) -> pd.Series:
    """Rolling z-score to flag statistically extreme spreads."""
    mu = s.rolling(window).mean()
    sd = s.rolling(window).std()
    return (s - mu) / sd
