"""
Example local configuration for the EODHD intraday market-making notebook.

Usage:
1. Copy this file to config.py
2. Replace the placeholder API token with your own EODHD API key
3. Keep config.py out of GitHub by listing it in .gitignore
"""

EODHD_API_TOKEN = "YOUR_EODHD_API_TOKEN_HERE"

# EODHD symbol format is SYMBOL.EXCHANGE, e.g. AAPL.US for Apple on US exchanges.
EODHD_TICKERS = [
    "AAPL.US",
    "MSFT.US",
    "NVDA.US",
]

# EODHD intraday intervals: "1m", "5m", or "1h".
EODHD_INTERVAL = "1m"

# Use a completed US trading day for historical intraday replay.
# Change this to a valid past trading date in YYYY-MM-DD format.
EODHD_SESSION_DATE = "2026-05-29"

# Keep only 09:30-16:00 America/New_York bars.
EODHD_USE_REGULAR_HOURS = True

# Local cache directory for downloaded OHLCV data.
# This directory should usually be ignored by Git.
EODHD_CACHE_DIR = "data/eodhd_intraday"

# Market-making parameters used for the replay.
MM_GAMMA = 1e-3
MM_A = 0.02
MM_K = 20.0
MM_QMAX = 50
MM_SEED = 123
