# Avellaneda-Stoikov Market Making Inventory Control

This repository contains a Jupyter notebook implementation of a market making inventory-control simulator based on the Avellaneda-Stoikov framework.

The current version uses a simulated intraday mid-price process, exponential order-arrival intensities, Poisson executions, inventory limits, and an adverse-selection stress test to compare an inventory-aware market maker against a naive fixed-spread strategy. The repo is designed to be extended from a pure simulation notebook into an intraday-data-driven market making research sandbox.

## Notebook

- `avellaneda_stoikov_market_making_inventory_control.ipynb`  
  Main notebook containing the simulation engine, quote-generation logic, execution model, P&L tracking, Monte Carlo comparison, adverse-selection stress tests, and inventory/quote heatmaps.

## Project Objective

The goal of this project is to study how inventory-aware quoting affects market maker behavior and profitability under different market conditions.

The notebook focuses on four practical questions:

1. **Inventory control:** How should bid and ask quotes shift when the market maker accumulates long or short inventory?
2. **Execution risk:** How do order-arrival intensities translate quote distance into fill probability?
3. **Adverse selection:** What happens when filled trades are systematically followed by unfavorable price moves?
4. **Strategy comparison:** Does an Avellaneda-Stoikov-style strategy produce better risk-adjusted outcomes than a naive fixed-spread market maker?

## Current Implementation

The notebook implements the following components:

### 1. Parameterized simulation engine

A reusable `MMParams` container controls the main assumptions:

- simulation horizon
- time step
- initial mid-price
- volatility
- order-arrival intensity scale
- order-book depth parameter
- risk aversion
- inventory limit
- random seed

### 2. Brownian mid-price process

The mid-price is simulated as an additive Brownian process:

```text
S_{t+dt} = S_t + sigma * sqrt(dt) * Z_t
```

This keeps the simulation aligned with the continuous-time intuition in the Avellaneda-Stoikov setup while making the notebook easy to inspect and modify.

### 3. Avellaneda-Stoikov quote logic

The strategy computes an inventory-adjusted reservation price and bid-ask spread:

- Long inventory shifts quotes downward to encourage selling.
- Short inventory shifts quotes upward to encourage buying.
- Wider risk aversion and volatility assumptions increase the spread.
- Inventory limits prevent unlimited accumulation of risky positions.

### 4. Exponential fill intensity

Execution probability is modeled through exponential quote-distance intensity:

```text
lambda(delta) = A * exp(-k * delta)
```

This connects quoting aggressiveness directly to expected trade arrivals.

### 5. Naive fixed-spread benchmark

The notebook compares the inventory-aware strategy against a naive market maker using a fixed half-spread. This benchmark makes it easier to isolate the value of inventory-aware quote skewing.

### 6. Adverse-selection stress test

A simple adverse-selection mechanism is included:

- ask hit -> next price move is biased upward
- bid hit -> next price move is biased downward

This creates a more realistic stress environment where executions can be informative and potentially toxic.

### 7. Monte Carlo evaluation

The notebook runs repeated simulations under different random seeds and reports final P&L statistics for both strategies.

Example results from the current notebook show that the inventory-aware strategy can maintain stronger average P&L and lower instability than the naive benchmark under adverse-selection settings.

### 8. Quote and inventory visualization

The project includes visual diagnostics for:

- mid-price and quote paths
- inventory trajectories
- mark-to-market P&L
- bid-offset heatmaps
- ask-offset heatmaps
- spread heatmaps

These plots make the mechanics of inventory-aware quoting easier to understand.

## Key Findings

The current simulation suggests several useful conclusions:

- Inventory-aware quoting is not just a pricing formula; it actively changes trade direction incentives.
- Under adverse selection, naive fixed-spread quoting can accumulate losses because it does not respond sufficiently to inventory and toxic flow.
- The Avellaneda-Stoikov strategy can improve average P&L relative to a naive benchmark in the simulated settings.
- Monte Carlo analysis is necessary because single-path results are noisy and path-dependent.
- Heatmap diagnostics are useful for understanding how quote offsets change across inventory states.

## Planned Extension: Intraday Data API

This repository is intended to be updated with real intraday data.

Since an intraday data API is available, the next version can replace or supplement the simulated Brownian path with empirical market data.

Potential extensions include:

### 1. Intraday data ingestion

Add an API connector to retrieve:

- timestamped mid-prices
- bid and ask quotes
- trade prices and sizes
- intraday volume
- realized spread
- short-horizon returns

### 2. Empirical parameter calibration

Use intraday data to estimate:

- volatility `sigma`
- arrival intensity scale `A`
- intensity decay parameter `k`
- baseline spread
- adverse-selection or short-term impact parameter
- intraday seasonality in volatility and liquidity

### 3. Realistic backtesting

Extend the simulator into a backtest framework:

- replay historical intraday price paths
- simulate limit-order fills using calibrated intensity
- track inventory, cash, realized P&L, unrealized P&L, and drawdown
- compare naive quoting, Avellaneda-Stoikov quoting, and calibrated variants

### 4. Strategy variants

Test additional quoting policies:

- fixed-spread market maker
- inventory-skewed fixed spread
- Avellaneda-Stoikov baseline
- volatility-adaptive Avellaneda-Stoikov
- liquidity-adaptive quote widening
- inventory hard-stop or soft-penalty variants

### 5. Evaluation dashboard

Add summary metrics such as:

- average final P&L
- P&L volatility
- Sharpe-like score
- max drawdown
- average absolute inventory
- inventory limit hit rate
- fill rate
- spread capture
- adverse-selection loss

## Repository Structure

```text
.
├── README.md
└── avellaneda_stoikov_market_making_inventory_control.ipynb
```

## How to Run

Open the notebook in Jupyter, JupyterLab, VS Code, or Google Colab and run the cells from top to bottom.

The current version only requires standard scientific Python libraries:

- `numpy`
- `matplotlib`

Future versions with intraday API integration may require additional packages depending on the data provider.

## Why This Project Is Useful

This repo is a compact but extensible market microstructure project. It demonstrates:

- quantitative modeling of market maker inventory risk
- stochastic simulation of price paths and fills
- benchmark comparison between quoting strategies
- adverse-selection stress testing
- Monte Carlo evaluation
- visualization of inventory-dependent quote behavior
- a clear path from toy simulation to real intraday-data-based research

## Caveats

The current notebook is a simulation study, not a production trading system.

The Brownian price process, exponential intensity function, and adverse-selection rule are simplified assumptions. They are useful for understanding the mechanics of inventory-aware market making, but real markets require empirical calibration, exchange-specific microstructure assumptions, latency modeling, fee/rebate treatment, and robust risk controls.

The results should therefore be interpreted as a research prototype and educational simulation rather than live trading advice.
