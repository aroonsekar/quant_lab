"""
core/data.py
Market data fetching with Streamlit caching and timezone normalisation.
"""

import yfinance as yf
import pandas as pd
import streamlit as st
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_stock_data(ticker: str, period: str = "1y") -> pd.DataFrame:
    """
    Fetches historical OHLCV data for a single ticker.
    Results are cached for 1 hour to prevent API rate limiting.
    """
    try:
        logger.info(f"Fetching {period} data for {ticker}...")
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)

        if df.empty:
            raise ValueError(f"No data found for ticker '{ticker}'. Check the symbol and try again.")

        if df.index.tz is not None:
            df.index = df.index.tz_convert(None)

        return df
    except Exception as e:
        logger.error(f"Failed to fetch data for {ticker}: {e}")
        raise RuntimeError(f"Data Pipeline Error: {str(e)}")


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_multiple_tickers(tickers: tuple[str, ...], period: str = "1y") -> dict[str, pd.DataFrame | None]:
    """
    Fetches data for multiple tickers.
    Returns a dict of {ticker: DataFrame | None}.
    Uses a tuple (not list) for hashability with st.cache_data.
    """
    result = {}
    for ticker in tickers:
        ticker = ticker.strip().upper()
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)
            if df.empty:
                result[ticker] = None
                logger.warning(f"No data for ticker: {ticker}")
                continue
            if df.index.tz is not None:
                df.index = df.index.tz_convert(None)
            result[ticker] = df
            logger.info(f"Fetched {len(df)} rows for {ticker}")
        except Exception as e:
            logger.warning(f"Could not fetch {ticker}: {e}")
            result[ticker] = None
    return result


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_benchmark_data(period: str = "1y") -> pd.DataFrame:
    """
    Fetches benchmark data (FTSE 100 and S&P 500) for baseline comparisons.
    """
    benchmarks = {"FTSE 100": "^FTSE", "S&P 500": "^GSPC"}
    data = {}

    for name, ticker in benchmarks.items():
        try:
            stock = yf.Ticker(ticker)
            df = stock.history(period=period)
            if df.index.tz is not None:
                df.index = df.index.tz_convert(None)
            data[name] = df["Close"]
        except Exception as e:
            logger.warning(f"Could not fetch benchmark {name}: {e}")

    if data:
        return pd.DataFrame(data)
    return pd.DataFrame()