"""End-to-end run: fetch data, compute spreads + arb, produce charts + stats."""
from __future__ import annotations

from pathlib import Path

from src.arbitrage import CostStack, arb_margins, summarize
from src.fetch_data import build_panel
from src.plots import plot_arb, plot_prices, plot_spreads
from src.spreads import compute_spreads, rolling_zscore

OUT_DIR = Path(__file__).resolve().parent / "outputs"


def main() -> None:
    print("Fetching data...")
    panel = build_panel(start="2019-01-01")
    panel.to_csv(OUT_DIR / "panel.csv")
    print(f"Panel: {panel.shape[0]} rows, {panel.shape[1]} cols")

    print("Computing spreads...")
    spreads = compute_spreads(panel)
    spreads.to_csv(OUT_DIR / "spreads.csv")

    print("Computing arb margins...")
    margins = arb_margins(panel, CostStack())
    margins.to_csv(OUT_DIR / "arb_margins.csv")

    stats = summarize(margins)
    stats.to_csv(OUT_DIR / "arb_summary.csv")
    print("\nArb margin summary:")
    print(stats)

    print("\nPlotting...")
    plot_prices(panel)
    plot_spreads(spreads)
    plot_arb(margins)

    # Flag statistically extreme spread days (|z| > 2, rolling 1y)
    if "jkm_ttf" in spreads:
        z = rolling_zscore(spreads["jkm_ttf"].dropna())
        extremes = z[z.abs() > 2].tail(10)
        print(f"\nRecent extreme JKM-TTF spread days (|z|>2):\n{extremes}")

    print(f"\nDone. Outputs in {OUT_DIR}")


if __name__ == "__main__":
    main()
