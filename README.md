# Avellaneda-Stoikov Market Making with EODHD Intraday Replay

This repository contains a market-making inventory-control simulator based on the Avellaneda-Stoikov framework.

The project starts from a pure simulation notebook and extends it into an intraday-data-driven replay framework using EODHD intraday OHLCV bars. The current version compares an inventory-aware Avellaneda-Stoikov market maker against a naive fixed-spread market maker across three US equities: `AAPL.US`, `MSFT.US`, and `NVDA.US`.

## Notebook

- `avellaneda_stoikov_market_making_eodhd_three_tickers.ipynb`  
  Main notebook containing the simulation engine, secure EODHD API loading, intraday data ingestion, parameter calibration, Avellaneda-Stoikov replay, naive benchmark replay, three-ticker comparison table, and diagnostic plots.

## Project Objective

The goal of this project is to study how inventory-aware quoting affects market maker behavior under empirical intraday price paths.

The notebook focuses on four practical questions:

1. **Inventory control:** How should bid and ask quotes shift when the market maker accumulates long or short inventory?
2. **Execution risk:** How do quote distances map into simulated fill probabilities?
3. **Intraday replay:** How does the strategy behave when the Brownian price path is replaced by real intraday price bars?
4. **Strategy comparison:** Does an Avellaneda-Stoikov-style strategy produce better risk control than a naive fixed-spread market maker?

## Repository Structure

```text
.
├── .gitignore
├── README.md
├── config_example.py
├── config.py                         # local only; ignored by Git
└── avellaneda_stoikov_market_making_eodhd_three_tickers.ipynb
```

## Secure API Configuration

The notebook reads the EODHD API token from a local `config.py` file. This file should not be committed to GitHub.

Create a local `config.py` by copying the example file:

```bash
cp config_example.py config.py
```

Then edit `config.py`:

```python
EODHD_API_TOKEN = "YOUR_REAL_EODHD_API_TOKEN"

EODHD_TICKERS = [
    "AAPL.US",
    "MSFT.US",
    "NVDA.US",
]

EODHD_INTERVAL = "1m"
EODHD_SESSION_DATE = "2026-05-29"
EODHD_USE_REGULAR_HOURS = True

EODHD_CACHE_DIR = "data/eodhd_intraday"

MM_GAMMA = 1e-3
MM_A = 0.02
MM_K = 20.0
MM_QMAX = 50
MM_SEED = 123
```

The `.gitignore` file should include:

```gitignore
config.py
.env
*.env
__pycache__/
.ipynb_checkpoints/
data/eodhd_intraday/
data/raw/
data/cache/
outputs/
.DS_Store
```

## Methodology

### 1. EODHD Intraday Data

The notebook fetches one-minute intraday OHLCV bars for each ticker. Since the EODHD intraday endpoint provides OHLCV bars rather than a full limit order book, the notebook uses the bar close as a simple mid-price proxy:

```text
mid_t = close_t
```

This makes the project an intraday price-path replay, not a full production-grade order-book backtest.

### 2. Empirical Parameter Calibration

For each ticker, the notebook calibrates the toy market-making parameters from the observed price path:

- `S0`: first observed intraday mid price
- `dt`: median bar interval in seconds
- `sigma`: standard deviation of price changes divided by `sqrt(dt)`
- `A`, `k`, `gamma`, and `Qmax`: configurable strategy assumptions

The current version keeps `A` and `k` as controlled assumptions because OHLCV bars do not contain enough information to empirically estimate true limit-order arrival intensities.

### 3. Avellaneda-Stoikov Strategy

The Avellaneda-Stoikov market maker computes an inventory-adjusted reservation price and spread. When inventory becomes long, quotes shift downward to encourage selling; when inventory becomes short, quotes shift upward to encourage buying.

### 4. Naive Fixed-Spread Benchmark

The naive benchmark uses a fixed half-spread and does not adjust quotes based on inventory. This benchmark is intentionally simple, so it can reveal the value and trade-offs of inventory-aware quoting.

### 5. Simulated Fills

Both strategies use the same exponential fill-intensity model:

```text
lambda(delta) = A * exp(-k * delta)
```

A closer quote has a higher simulated fill probability, while a wider quote has a lower fill probability.

## Empirical Replay Results

The following run uses one-minute regular-session bars on `2026-05-29` for `AAPL.US`, `MSFT.US`, and `NVDA.US`.

| symbol   |   intraday_return_pct |   sigma_per_sqrt_second |   as_final_pnl |   naive_final_pnl |   as_minus_naive_pnl |   as_trades |   naive_trades |   as_avg_abs_inventory |   naive_avg_abs_inventory |   as_max_abs_inventory |   naive_max_abs_inventory |   as_max_drawdown |   naive_max_drawdown |
|:---------|----------------------:|------------------------:|---------------:|------------------:|---------------------:|------------:|---------------:|-----------------------:|--------------------------:|-----------------------:|--------------------------:|------------------:|---------------------:|
| AAPL.US  |                -0.564 |                   0.021 |         -5.173 |            51.322 |              -56.495 |         342 |            249 |                  1.777 |                     9.847 |                     10 |                        26 |            15.978 |               19.120 |
| MSFT.US  |                 3.033 |                   0.051 |        -19.099 |            62.824 |              -81.923 |         328 |            129 |                  0.877 |                     7.325 |                      6 |                        13 |            22.175 |               41.425 |
| NVDA.US  |                -0.714 |                   0.036 |         27.140 |            39.090 |              -11.950 |         340 |            211 |                  1.238 |                     2.491 |                      9 |                        10 |             8.112 |                5.412 |

## Result Interpretation

The main result is a trade-off between **raw P&L** and **inventory risk control**.

In this particular replay, the naive fixed-spread strategy produces higher final P&L for all three tickers. However, it does so while carrying materially larger inventory exposure. For example, on `AAPL.US`, the naive strategy has an average absolute inventory of about `9.85` shares versus `1.78` for the Avellaneda-Stoikov strategy. On `MSFT.US`, the gap is about `7.32` versus `0.88`.

This means the naive strategy is not necessarily "better"; it is taking more directional inventory risk. The Avellaneda-Stoikov strategy is behaving more like a risk-controlled market maker: it actively neutralizes inventory and avoids large position buildup, even when that reduces realized P&L.

The `MSFT.US` case is especially informative. MSFT had the strongest intraday trend in this run, rising about `3.03%`. The naive strategy benefited from this environment and ended with higher P&L, but it also experienced a much larger max drawdown: about `41.43` versus `22.18` for the Avellaneda-Stoikov strategy. This supports the idea that inventory-aware quoting can reduce downside instability, even when it gives up upside from accidental directional exposure.

The `NVDA.US` result shows that the risk-control advantage is not automatic. The Avellaneda-Stoikov strategy achieved positive P&L, but its max drawdown was higher than the naive benchmark in this specific path. This highlights the need for parameter calibration rather than assuming the theoretical strategy will dominate under every empirical path.

## Key Takeaways

- The EODHD integration successfully converts the notebook from pure Brownian simulation into empirical intraday replay.
- The naive strategy wins on raw final P&L in this run, but with substantially larger inventory exposure.
- The Avellaneda-Stoikov strategy is better interpreted as an inventory-risk-control mechanism, not a guaranteed P&L maximizer.
- On strongly trending days, a naive market maker may look profitable because it unintentionally carries directional exposure.
- With only OHLCV bars, fill intensities are still simulated rather than empirically observed.
- The next research step is to calibrate `A`, `k`, `gamma`, and spread assumptions using richer quote, trade, or order-book data.

## Current Limitations

This is a research prototype, not a production trading system.

Important simplifications include:

- bar close is used as a mid-price proxy;
- no real bid/ask quote data;
- no queue-position modeling;
- no order cancellations or partial fills;
- no transaction fees or rebates;
- no latency or market-impact modeling;
- no empirical calibration of true limit-order fill probabilities.

Therefore, the current results should be interpreted as an empirical replay experiment for inventory-control behavior, not as evidence of live trading profitability.

## Future Extensions

Natural next steps include:

1. Add more trading dates and report average performance across many sessions.
2. Sweep `gamma`, `A`, `k`, and `Qmax` to study parameter sensitivity.
3. Add transaction costs, fees, and rebates.
4. Replace OHLCV mid-price proxy with real bid/ask quote data if available.
5. Estimate fill intensities from observed trades or quote updates.
6. Add intraday volatility and liquidity seasonality.
7. Build a multi-day dashboard with P&L, drawdown, inventory exposure, and fill-rate summaries.

## Why This Project Is Useful

This repo demonstrates a full path from theory to empirical prototype:

- Avellaneda-Stoikov inventory-aware quoting
- stochastic fill simulation
- naive benchmark comparison
- secure API configuration
- intraday data ingestion
- cross-ticker replay
- P&L and inventory diagnostics
- careful interpretation of strategy trade-offs

The key lesson is that market-making evaluation should not be based only on final P&L. A strategy that earns more money by carrying larger inventory may be less robust than a strategy that earns less but controls exposure more tightly.
