# LNG Regional Spread & Arbitrage Analysis

Python toolkit to pull the three global gas benchmarks — **Henry Hub (US)**, **TTF (Europe)**, **JKM (Asia)** — and compute:

1. Regional price differentials (`JKM–TTF`, `TTF–HH`, `JKM–HH`).
2. Implied arbitrage margin for US Gulf Coast LNG cargoes to Europe / Asia, netting out liquefaction, shipping, and regas.
3. Rolling z-scores to flag statistically extreme spread days.

## Structure

```
lng-spread-analysis/
├── main.py                 # end-to-end run
├── src/
│   ├── fetch_data.py       # FRED + Yahoo Finance data pulls
│   ├── spreads.py          # geographic spreads + z-score
│   ├── arbitrage.py        # cost stack + implied margins
│   └── plots.py            # matplotlib charts
├── data/                   # raw inputs (JKM CSV goes here)
├── outputs/                # charts + result CSVs
├── requirements.txt
└── .gitignore
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Data

| Series      | Source                                          | Notes                            |
|-------------|-------------------------------------------------|----------------------------------|
| Henry Hub   | FRED `DHHNGSP` (public CSV, no key)             | USD/MMBtu, daily                 |
| TTF futures | Yahoo Finance `TTF=F`                           | EUR/MWh, converted with EUR/USD  |
| EUR/USD     | FRED `DEXUSEU`                                  | USD per 1 EUR                    |
| JKM         | **Manual** — drop `data/jkm_prices.csv`         | See below                        |

### JKM

There is no reliable free JKM feed. Options:

- **S&P Global Platts** free monthly PDF (JKM assessment).
- **Refinitiv / Bloomberg trial** — export CSV.
- **METI** publishes Japan LNG import prices as a proxy.
- Copy from press releases (Shell / TotalEnergies quarterly filings often cite JKM).

Format the file exactly like `data/jkm_prices.csv.example`:

```csv
date,jkm_usd_mmbtu
2024-01-31,9.85
...
```

## Run

```bash
python main.py
```

Produces:

- `outputs/prices.png` — three benchmarks on one axis.
- `outputs/spreads.png` — regional differentials.
- `outputs/arb_margins.png` — US→EU and US→Asia implied margins.
- `outputs/*.csv` — underlying data + summary stats.

## Cost stack assumptions (`src/arbitrage.py`)

| Item                          | USD/MMBtu |
|-------------------------------|-----------|
| Liquefaction tolling fee      | 2.50      |
| Shipping US Gulf → NW Europe  | 0.80      |
| Shipping US Gulf → NE Asia    | 1.80      |
| Regasification at destination | 0.30      |

Override by instantiating your own `CostStack(...)`.

## CV line

> Built a Python pipeline pulling Henry Hub, TTF and JKM gas prices, computing regional
> spreads and implied US LNG export arbitrage margins after netting liquefaction, shipping
> and regas costs; identified periods where cargo re-routing was economically triggered.

## Disclaimer

Educational only. Cost assumptions are round-number industry estimates and will not match
any specific counterparty's economics.
