import pandas as pd
import yfinance as yf
from screener.indicators import add_indicators
from screener.setups import detect_setups

DEFAULT_NIFTY50 = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "ICICIBANK.NS", "INFY.NS",
    "BHARTIARTL.NS", "SBIN.NS", "LICI.NS", "ITC.NS", "HINDUNILVR.NS",
    "LT.NS", "BAJFINANCE.NS", "HCLTECH.NS", "MARUTI.NS", "SUNPHARMA.NS",
    "ADANIENT.NS", "KOTAKBANK.NS", "TITAN.NS", "ONGC.NS", "TATAMOTORS.NS",
    "NTPC.NS", "AXISBANK.NS", "ULTRACEMCO.NS", "M&M.NS", "WIPRO.NS",
]


def scan_tickers(tickers: list[str], period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    """Download OHLCV data for tickers and scan all 50 setups."""
    results = []
    for ticker in tickers:
        ticker = ticker.strip()
        if not ticker:
            continue
        try:
            df = yf.download(ticker, period=period, interval=interval, progress=False)
            if df.empty or len(df) < 60:
                continue
            df = add_indicators(df)
            matches = detect_setups(df)
            last_close = round(float(df["Close"].iloc[-1]), 2)
            for m in matches:
                row = {"Ticker": ticker, "Close": last_close, **m}
                results.append(row)
        except Exception as exc:
            print(f"[WARN] Skipped {ticker}: {exc}")

    return pd.DataFrame(results)
