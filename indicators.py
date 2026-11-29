import numpy as np
import pandas as pd


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Add technical indicators required for all 50 setups."""
    df = df.copy()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    close = df["Close"]
    high = df["High"]
    low = df["Low"]
    open_ = df["Open"]

    # EMAs & SMAs
    df["EMA_9"] = close.ewm(span=9, adjust=False).mean()
    df["EMA_20"] = close.ewm(span=20, adjust=False).mean()
    df["EMA_50"] = close.ewm(span=50, adjust=False).mean()
    df["SMA_50"] = close.rolling(50).mean()
    df["SMA_200"] = close.rolling(200).mean()

    # RSI (14)
    delta = close.diff()
    gain = delta.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean()
    loss = (-delta.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rs = gain / loss.replace(0, np.nan)
    df["RSI"] = 100 - (100 / (1 + rs))

    # Bollinger Bands (20, 2)
    bb_mid = close.rolling(20).mean()
    bb_std = close.rolling(20).std()
    df["BB_UPPER"] = bb_mid + 2 * bb_std
    df["BB_LOWER"] = bb_mid - 2 * bb_std
    df["BB_WIDTH"] = (df["BB_UPPER"] - df["BB_LOWER"]) / bb_mid

    # ATR (14)
    tr = pd.concat(
        [
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs(),
        ],
        axis=1,
    ).max(axis=1)
    df["ATR"] = tr.rolling(14).mean()

    # Candle body & shadows
    df["BODY"] = (close - open_).abs()
    df["RANGE"] = (high - low).replace(0, np.nan)
    df["UPPER_WICK"] = high - pd.concat([open_, close], axis=1).max(axis=1)
    df["LOWER_WICK"] = pd.concat([open_, close], axis=1).min(axis=1) - low
    df["IS_BULL"] = close > open_
    df["IS_BEAR"] = close < open_

    # Rolling swing highs/lows
    df["SWING_HIGH_20"] = high.rolling(20).max()
    df["SWING_LOW_20"] = low.rolling(20).min()
    df["SWING_HIGH_50"] = high.rolling(50).max()
    df["SWING_LOW_50"] = low.rolling(50).min()

    return df
