"""Matplotlib charts. Saved as PNG under /outputs."""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

OUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def plot_prices(panel: pd.DataFrame, path: Path | None = None) -> Path:
    fig, ax = plt.subplots(figsize=(11, 5))
    panel.plot(ax=ax)
    ax.set_title("LNG benchmark prices (USD/MMBtu)")
    ax.set_ylabel("USD/MMBtu")
    ax.set_xlabel("")
    ax.legend(loc="upper left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = path or OUT_DIR / "prices.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def plot_spreads(spreads: pd.DataFrame, path: Path | None = None) -> Path:
    fig, ax = plt.subplots(figsize=(11, 5))
    spreads.plot(ax=ax)
    ax.axhline(0, color="black", lw=0.6)
    ax.set_title("Geographic gas spreads (USD/MMBtu)")
    ax.set_ylabel("Spread")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = path or OUT_DIR / "spreads.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def plot_arb(margins: pd.DataFrame, path: Path | None = None) -> Path:
    fig, ax = plt.subplots(figsize=(11, 5))
    margins.plot(ax=ax)
    ax.axhline(0, color="black", lw=0.6)
    ax.fill_between(
        margins.index, 0, margins.max().max(), alpha=0.05, color="green"
    )
    ax.set_title("Implied US LNG export arbitrage margin (USD/MMBtu)")
    ax.set_ylabel("Margin")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path = path or OUT_DIR / "arb_margins.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path
