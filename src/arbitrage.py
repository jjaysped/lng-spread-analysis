"""Implied arbitrage margin for US Gulf -> Europe / Asia LNG cargoes.

Cost stack (all USD/MMBtu, round-number industry estimates — override as needed):
    - Liquefaction tolling fee (US export terminal): 2.50
    - Regasification at destination:                 0.30
    - Shipping US Gulf -> NW Europe:                 0.80
    - Shipping US Gulf -> NE Asia (via Panama):      1.80
    - Fuel/boil-off, port fees (rolled in):          included above

Implied margin = destination price - Henry Hub - (liq + ship + regas)
A positive margin = the cargo is theoretically in the money.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class CostStack:
    liquefaction: float = 2.50
    regas: float = 0.30
    shipping_eu: float = 0.80
    shipping_asia: float = 1.80

    def us_to_eu(self) -> float:
        return self.liquefaction + self.shipping_eu + self.regas

    def us_to_asia(self) -> float:
        return self.liquefaction + self.shipping_asia + self.regas


def arb_margins(panel: pd.DataFrame, costs: CostStack | None = None) -> pd.DataFrame:
    costs = costs or CostStack()
    out = pd.DataFrame(index=panel.index)
    hh = panel.get("henry_hub_usd_mmbtu")
    ttf = panel.get("ttf_usd_mmbtu")
    jkm = panel.get("jkm_usd_mmbtu")
    if hh is not None and ttf is not None:
        out["us_to_eu_margin"] = ttf - hh - costs.us_to_eu()
    if hh is not None and jkm is not None:
        out["us_to_asia_margin"] = jkm - hh - costs.us_to_asia()
    return out.dropna(how="all")


def summarize(margins: pd.DataFrame) -> pd.DataFrame:
    """Quick descriptive stats + % of days in-the-money."""
    rows = {}
    for col in margins.columns:
        s = margins[col].dropna()
        rows[col] = {
            "mean": s.mean(),
            "std": s.std(),
            "min": s.min(),
            "max": s.max(),
            "pct_days_positive": (s > 0).mean() * 100,
        }
    return pd.DataFrame(rows).T.round(2)
