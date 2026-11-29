import numpy as np
import pandas as pd
from scipy.signal import argrelextrema


SETUPS_CATALOG = {
    1: ("Breakout Setup", "Bullish", "Price closes decisively above 20-day resistance"),
    2: ("Breakout + Retest", "Bullish", "Broke resistance recently and retests level as support"),
    3: ("Support Bounce", "Bullish", "Price touches 20-day support zone and prints bullish bounce"),
    4: ("Resistance Rejection", "Bearish", "Price tests 20-day resistance and rejects lower"),
    5: ("Trendline Breakout", "Bullish", "Price breaks above descending 20-bar linear trendline"),
    6: ("Trendline Retest", "Bullish", "Price pulls back to rising 20-bar trendline and bounces"),
    7: ("Double Bottom", "Bullish", "W-pattern with two equal lows followed by neckline breakout"),
    8: ("Double Top", "Bearish", "M-pattern with two equal highs followed by neckline breakdown"),
    9: ("Head & Shoulders", "Bearish", "Higher middle peak flanked by two lower shoulders"),
    10: ("Inverse Head & Shoulders", "Bullish", "Lower middle trough flanked by two higher shoulders"),
    11: ("Ascending Triangle", "Bullish", "Flat resistance with rising swing lows"),
    12: ("Descending Triangle", "Bearish", "Flat support with falling swing highs"),
    13: ("Symmetrical Triangle", "Neutral/Breakout", "Converging highs and lows with imminent breakout"),
    14: ("Bull Flag", "Bullish", "Strong prior impulse up followed by tight downward pullback"),
    15: ("Bear Flag", "Bearish", "Strong prior impulse down followed by tight upward pullback"),
    16: ("Rising Wedge", "Bearish", "Upward-sloping converging channel breaking down"),
    17: ("Falling Wedge", "Bullish", "Downward-sloping converging channel breaking out"),
    18: ("Cup & Handle", "Bullish", "Rounded U-base recovery with shallow handle consolidation"),
    19: ("Bullish Engulfing", "Bullish", "Green candle body completely engulfs prior red body at swing low"),
    20: ("Bearish Engulfing", "Bearish", "Red candle body completely engulfs prior green body at swing high"),
    21: ("Pin Bar / Hammer", "Bullish", "Long lower wick (>=2x body) after downtrend"),
    22: ("Shooting Star", "Bearish", "Long upper wick (>=2x body) after uptrend"),
    23: ("Morning Star", "Bullish", "3-candle reversal: bearish, small indecision, strong bullish"),
    24: ("Evening Star", "Bearish", "3-candle reversal: bullish, small indecision, strong bearish"),
    25: ("Inside Bar Breakout", "Breakout", "Candle range inside prior bar followed by directional break"),
    26: ("Fakeout (False Break)", "Reversal", "Pierced key 20-day high/low intraday but closed back inside"),
    27: ("Liquidity Sweep", "Bullish", "Swept below 20-day low and reclaimed above it"),
    28: ("Order Block (OB)", "Bullish", "Retest of last bearish candle before a strong bullish impulse"),
    29: ("Fair Value Gap (FVG)", "Bullish", "3-candle bullish imbalance gap (Candle 1 High < Candle 3 Low)"),
    30: ("Break of Structure (BOS)", "Bullish", "Higher high printed in an existing uptrend"),
    31: ("Change of Character (CHoCH)", "Bullish", "First higher high after a sequence of lower highs/lows"),
    32: ("Supply Zone", "Bearish", "Price enters strong drop-base-drop / rally-base-drop origin"),
    33: ("Demand Zone", "Bullish", "Price enters strong rally-base-rally / drop-base-rally origin"),
    34: ("Range Trading", "Neutral", "Price oscillating between flat 20-day support and resistance"),
    35: ("Higher Low Entry", "Bullish", "Uptrend pullback forming a higher low above EMA 20"),
    36: ("Lower High Entry", "Bearish", "Downtrend rally forming a lower high below EMA 20"),
    37: ("EMA Bounce", "Bullish", "Price pulls back to EMA 20 in uptrend and bounces"),
    38: ("Golden Cross", "Bullish", "50 SMA crosses above 200 SMA"),
    39: ("Death Cross", "Bearish", "50 SMA crosses below 200 SMA"),
    40: ("RSI Bullish Divergence", "Bullish", "Price makes lower low while RSI makes higher low"),
    41: ("RSI Bearish Divergence", "Bearish", "Price makes higher high while RSI makes lower high"),
    42: ("Bollinger Squeeze", "Breakout", "Bollinger Band width at 60-day low signaling volatility expansion"),
    43: ("Fibonacci 61.8%", "Bullish", "Pullback retraces ~61.8% of recent 30-day swing impulse"),
    44: ("Triple Bottom", "Bullish", "Three equal lows holding support before upside breakout"),
    45: ("Rounding Bottom", "Bullish", "Gradual saucer-shaped transition from downtrend to uptrend"),
    46: ("Channel Trading", "Trend", "Price respecting parallel rising/falling regression channel"),
    47: ("Three White Soldiers", "Bullish", "Three consecutive strong bullish candles with higher closes"),
    48: ("Session / Opening Range Breakout", "Breakout", "Break above prior 5-bar consolidation range"),
    49: ("Breakdown + Retest", "Bearish", "Broke support recently and retests level as resistance"),
    50: ("Three Black Crows", "Bearish", "Three consecutive strong bearish candles with lower closes"),
}


def detect_setups(df: pd.DataFrame) -> list[dict]:
    """Evaluate all 50 setups on the latest bar of an OHLCV DataFrame."""
    if len(df) < 60:
        return []

    matches = []
    c = df["Close"].values
    h = df["High"].values
    l = df["Low"].values
    o = df["Open"].values
    ema20 = df["EMA_20"].values
    sma50 = df["SMA_50"].values
    sma200 = df["SMA_200"].values
    rsi = df["RSI"].values
    atr = df["ATR"].values

    last_c, prev_c = c[-1], c[-2]
    last_h, last_l, last_o = h[-1], l[-1], o[-1]
    res20 = np.max(h[-21:-1])
    sup20 = np.min(l[-21:-1])
    res50 = np.max(h[-51:-1])
    sup50 = np.min(l[-51:-1])

    # Local extrema for chart patterns
    max_idx = argrelextrema(h[-45:], np.greater, order=3)[0]
    min_idx = argrelextrema(l[-45:], np.less, order=3)[0]

    def add(setup_id: int, entry: float, sl: float, tp: float):
        name, bias, desc = SETUPS_CATALOG[setup_id]
        matches.append(
            {
                "Setup #": setup_id,
                "Setup Name": name,
                "Bias": bias,
                "Entry": round(float(entry), 2),
                "Stop Loss": round(float(sl), 2),
                "Target (TP)": round(float(tp), 2),
                "Notes": desc,
            }
        )

    risk = max(atr[-1], last_c * 0.01)

    # 1. Breakout Setup
    if last_c > res20 and prev_c <= res20:
        add(1, last_c, res20 - risk, last_c + 2 * risk)

    # 2. Breakout + Retest
    if np.max(c[-6:-2]) > res20 and abs(last_l - res20) <= 0.5 * risk and last_c > res20:
        add(2, last_c, res20 - risk, last_c + 2 * risk)

    # 3. Support Bounce
    if abs(last_l - sup20) <= 0.5 * risk and last_c > last_o and last_c > sup20:
        add(3, last_c, sup20 - 0.5 * risk, last_c + 2 * risk)

    # 4. Resistance Rejection
    if abs(last_h - res20) <= 0.5 * risk and last_c < last_o and last_c < res20:
        add(4, last_c, res20 + 0.5 * risk, last_c - 2 * risk)

    # 5. Trendline Breakout (descending 20-bar slope)
    x = np.arange(20)
    slope, intercept = np.polyfit(x, h[-21:-1], 1)
    tl_val = slope * 20 + intercept
    if slope < 0 and last_c > tl_val and prev_c <= tl_val:
        add(5, last_c, last_l - 0.5 * risk, last_c + 2 * risk)

    # 6. Trendline Retest (ascending 20-bar slope)
    slope_up, intercept_up = np.polyfit(x, l[-21:-1], 1)
    tl_up = slope_up * 20 + intercept_up
    if slope_up > 0 and abs(last_l - tl_up) <= 0.5 * risk and last_c > tl_up:
        add(6, last_c, tl_up - 0.5 * risk, last_c + 2 * risk)

    # 7. Double Bottom
    if len(min_idx) >= 2:
        l1, l2 = l[-45:][min_idx[-2]], l[-45:][min_idx[-1]]
        neckline = np.max(h[-45:][min_idx[-2] : min_idx[-1] + 1])
        if abs(l1 - l2) <= 0.6 * risk and last_c > neckline and prev_c <= neckline:
            add(7, last_c, min(l1, l2) - 0.5 * risk, last_c + (neckline - min(l1, l2)))

    # 8. Double Top
    if len(max_idx) >= 2:
        h1, h2 = h[-45:][max_idx[-2]], h[-45:][max_idx[-1]]
        neckline = np.min(l[-45:][max_idx[-2] : max_idx[-1] + 1])
        if abs(h1 - h2) <= 0.6 * risk and last_c < neckline and prev_c >= neckline:
            add(8, last_c, max(h1, h2) + 0.5 * risk, last_c - (max(h1, h2) - neckline))

    # 9. Head & Shoulders
    if len(max_idx) >= 3:
        s1, head, s2 = h[-45:][max_idx[-3]], h[-45:][max_idx[-2]], h[-45:][max_idx[-1]]
        if head > s1 and head > s2 and abs(s1 - s2) <= risk and last_c < ema20[-1]:
            add(9, last_c, head + 0.5 * risk, last_c - (head - ema20[-1]))

    # 10. Inverse H&S
    if len(min_idx) >= 3:
        s1, head, s2 = l[-45:][min_idx[-3]], l[-45:][min_idx[-2]], l[-45:][min_idx[-1]]
        if head < s1 and head < s2 and abs(s1 - s2) <= risk and last_c > ema20[-1]:
            add(10, last_c, head - 0.5 * risk, last_c + (ema20[-1] - head))

    # 11. Ascending Triangle
    if len(min_idx) >= 2 and abs(np.max(h[-20:-1]) - res20) <= 0.4 * risk:
        if l[-45:][min_idx[-1]] > l[-45:][min_idx[-2]] and last_c > res20:
            add(11, last_c, l[-45:][min_idx[-1]], last_c + 2 * risk)

    # 12. Descending Triangle
    if len(max_idx) >= 2 and abs(np.min(l[-20:-1]) - sup20) <= 0.4 * risk:
        if h[-45:][max_idx[-1]] < h[-45:][max_idx[-2]] and last_c < sup20:
            add(12, last_c, h[-45:][max_idx[-1]], last_c - 2 * risk)

    # 13. Symmetrical Triangle
    if len(max_idx) >= 2 and len(min_idx) >= 2:
        if h[-45:][max_idx[-1]] < h[-45:][max_idx[-2]] and l[-45:][min_idx[-1]] > l[-45:][min_idx[-2]]:
            if last_c > h[-45:][max_idx[-1]]:
                add(13, last_c, l[-45:][min_idx[-1]], last_c + 2 * risk)

    # 14. Bull Flag
    impulse_up = (c[-8] - c[-18]) > 2.5 * risk
    flag_down = c[-1] < c[-8] and (np.max(h[-7:]) - np.min(l[-7:])) < 1.8 * risk
    if impulse_up and flag_down and last_c > h[-2]:
        add(14, last_c, np.min(l[-7:]) - 0.3 * risk, last_c + 2.5 * risk)

    # 15. Bear Flag
    impulse_dn = (c[-18] - c[-8]) > 2.5 * risk
    flag_up = c[-1] > c[-8] and (np.max(h[-7:]) - np.min(l[-7:])) < 1.8 * risk
    if impulse_dn and flag_up and last_c < l[-2]:
        add(15, last_c, np.max(h[-7:]) + 0.3 * risk, last_c - 2.5 * risk)

    # 16. Rising Wedge
    if slope_up > 0 and slope > 0 and slope < slope_up and last_c < tl_up:
        add(16, last_c, last_h + 0.5 * risk, last_c - 2 * risk)

    # 17. Falling Wedge
    if slope < 0 and slope_up < 0 and slope < slope_up and last_c > tl_val:
        add(17, last_c, last_l - 0.5 * risk, last_c + 2 * risk)

    # 18. Cup & Handle
    mid_low = np.min(l[-40:-10])
    if c[-40] > mid_low + 2 * risk and c[-8] > mid_low + 2 * risk and last_c > np.max(h[-8:-1]):
        add(18, last_c, np.min(l[-8:]) - 0.3 * risk, last_c + 2 * risk)

    # 19. Bullish Engulfing
    if c[-2] < o[-2] and last_c > last_o and last_o <= c[-2] and last_c >= o[-2] and last_l <= sup20 + risk:
        add(19, last_c, min(last_l, l[-2]) - 0.3 * risk, last_c + 2 * risk)

    # 20. Bearish Engulfing
    if c[-2] > o[-2] and last_c < last_o and last_o >= c[-2] and last_c <= o[-2] and last_h >= res20 - risk:
        add(20, last_c, max(last_h, h[-2]) + 0.3 * risk, last_c - 2 * risk)

    # 21. Pin Bar / Hammer
    if df["LOWER_WICK"].iloc[-1] >= 2 * df["BODY"].iloc[-1] and df["UPPER_WICK"].iloc[-1] <= 0.5 * df["BODY"].iloc[-1]:
        if last_c < ema20[-1]:
            add(21, last_c, last_l - 0.3 * risk, last_c + 2 * risk)

    # 22. Shooting Star
    if df["UPPER_WICK"].iloc[-1] >= 2 * df["BODY"].iloc[-1] and df["LOWER_WICK"].iloc[-1] <= 0.5 * df["BODY"].iloc[-1]:
        if last_c > ema20[-1]:
            add(22, last_c, last_h + 0.3 * risk, last_c - 2 * risk)

    # 23. Morning Star
    if (
        c[-3] < o[-3]
        and df["BODY"].iloc[-2] < 0.4 * df["BODY"].iloc[-3]
        and last_c > last_o
        and last_c > (o[-3] + c[-3]) / 2
    ):
        add(23, last_c, min(l[-3:]) - 0.3 * risk, last_c + 2 * risk)

    # 24. Evening Star
    if (
        c[-3] > o[-3]
        and df["BODY"].iloc[-2] < 0.4 * df["BODY"].iloc[-3]
        and last_c < last_o
        and last_c < (o[-3] + c[-3]) / 2
    ):
        add(24, last_c, max(h[-3:]) + 0.3 * risk, last_c - 2 * risk)

    # 25. Inside Bar Breakout
    if h[-2] < h[-3] and l[-2] > l[-3] and last_c > h[-3]:
        add(25, last_c, l[-2] - 0.3 * risk, last_c + 2 * risk)

    # 26. Fakeout (False Break)
    if last_h > res20 and last_c < res20:
        add(26, last_c, last_h + 0.3 * risk, last_c - 2 * risk)

    # 27. Liquidity Sweep
    if last_l < sup20 and last_c > sup20:
        add(27, last_c, last_l - 0.3 * risk, last_c + 2 * risk)

    # 28. Order Block (OB)
    for idx in range(-10, -3):
        if c[idx] < o[idx] and (c[idx + 2] - c[idx]) > 2 * risk:
            if l[idx] <= last_l <= h[idx] and last_c > last_o:
                add(28, last_c, l[idx] - 0.3 * risk, last_c + 2.5 * risk)
                break

    # 29. Fair Value Gap (FVG)
    if l[-1] > h[-3] and c[-2] > o[-2] and df["BODY"].iloc[-2] > risk:
        add(29, last_c, h[-3], last_c + 2 * risk)

    # 30. Break of Structure (BOS)
    if last_c > res50 and ema20[-1] > sma50[-1]:
        add(30, last_c, ema20[-1] - 0.5 * risk, last_c + 2 * risk)

    # 31. Change of Character (CHoCH)
    if len(max_idx) >= 2 and h[-45:][max_idx[-2]] < h[-45:][max_idx[0]] and last_c > h[-45:][max_idx[-1]]:
        add(31, last_c, sup20 - 0.3 * risk, last_c + 2 * risk)

    # 32. Supply Zone
    if abs(last_h - res50) <= 0.5 * risk and last_c < last_o:
        add(32, last_c, res50 + 0.5 * risk, last_c - 2.5 * risk)

    # 33. Demand Zone
    if abs(last_l - sup50) <= 0.5 * risk and last_c > last_o:
        add(33, last_c, sup50 - 0.5 * risk, last_c + 2.5 * risk)

    # 34. Range Trading
    if (res20 - sup20) < 3.5 * risk and sup20 < last_c < res20:
        if abs(last_l - sup20) < 0.7 * risk:
            add(34, last_c, sup20 - 0.4 * risk, res20)

    # 35. Higher Low Entry
    if len(min_idx) >= 2 and l[-45:][min_idx[-1]] > l[-45:][min_idx[-2]] and last_c > ema20[-1]:
        add(35, last_c, l[-45:][min_idx[-1]] - 0.3 * risk, last_c + 2 * risk)

    # 36. Lower High Entry
    if len(max_idx) >= 2 and h[-45:][max_idx[-1]] < h[-45:][max_idx[-2]] and last_c < ema20[-1]:
        add(36, last_c, h[-45:][max_idx[-1]] + 0.3 * risk, last_c - 2 * risk)

    # 37. EMA Bounce
    if ema20[-1] > sma50[-1] and abs(last_l - ema20[-1]) <= 0.4 * risk and last_c > ema20[-1] and last_c > last_o:
        add(37, last_c, ema20[-1] - 0.7 * risk, last_c + 2 * risk)

    # 38. Golden Cross
    if not np.isnan(sma200[-2]) and sma50[-2] <= sma200[-2] and sma50[-1] > sma200[-1]:
        add(38, last_c, sma200[-1] - risk, last_c + 3 * risk)

    # 39. Death Cross
    if not np.isnan(sma200[-2]) and sma50[-2] >= sma200[-2] and sma50[-1] < sma200[-1]:
        add(39, last_c, sma200[-1] + risk, last_c - 3 * risk)

    # 40. RSI Bullish Divergence
    if len(min_idx) >= 2:
        i1, i2 = min_idx[-2], min_idx[-1]
        if l[-45:][i2] < l[-45:][i1] and rsi[-45:][i2] > rsi[-45:][i1] and i2 >= 38:
            add(40, last_c, l[-45:][i2] - 0.4 * risk, last_c + 2 * risk)

    # 41. RSI Bearish Divergence
    if len(max_idx) >= 2:
        i1, i2 = max_idx[-2], max_idx[-1]
        if h[-45:][i2] > h[-45:][i1] and rsi[-45:][i2] < rsi[-45:][i1] and i2 >= 38:
            add(41, last_c, h[-45:][i2] + 0.4 * risk, last_c - 2 * risk)

    # 42. Bollinger Squeeze
    bb_w = df["BB_WIDTH"].iloc[-60:]
    if bb_w.iloc[-1] <= bb_w.quantile(0.10):
        add(42, last_c, last_c - risk, last_c + 2 * risk)

    # 43. Fibonacci 61.8%
    swing_hi = np.max(h[-30:-5])
    swing_lo = np.min(l[-30:-5])
    fib_618 = swing_hi - 0.618 * (swing_hi - swing_lo)
    if (swing_hi - swing_lo) > 2.5 * risk and abs(last_l - fib_618) <= 0.4 * risk and last_c > fib_618:
        add(43, last_c, fib_618 - 0.6 * risk, swing_hi)

    # 44. Triple Bottom
    if len(min_idx) >= 3:
        b1, b2, b3 = l[-45:][min_idx[-3]], l[-45:][min_idx[-2]], l[-45:][min_idx[-1]]
        if max(b1, b2, b3) - min(b1, b2, b3) <= 0.6 * risk and last_c > ema20[-1]:
            add(44, last_c, min(b1, b2, b3) - 0.4 * risk, last_c + 2.5 * risk)

    # 45. Rounding Bottom
    if c[-30] > c[-15] and last_c > c[-15] and last_c > sma50[-1] and c[-15] < sma50[-15]:
        add(45, last_c, sma50[-1] - 0.5 * risk, last_c + 2.5 * risk)

    # 46. Channel Trading
    if abs(slope - slope_up) < 0.15 * risk and (abs(last_l - tl_up) < 0.4 * risk or abs(last_h - tl_val) < 0.4 * risk):
        add(46, last_c, last_c - risk, last_c + 1.8 * risk)

    # 47. Three White Soldiers
    if (
        c[-3] > o[-3]
        and c[-2] > o[-2]
        and last_c > last_o
        and last_c > c[-2] > c[-3]
        and all(df["BODY"].iloc[-3:] > 0.6 * risk)
    ):
        add(47, last_c, l[-3] - 0.3 * risk, last_c + 2 * risk)

    # 48. Opening / Session Range Breakout
    range5_hi = np.max(h[-6:-1])
    range5_lo = np.min(l[-6:-1])
    if (range5_hi - range5_lo) < 1.5 * risk and last_c > range5_hi:
        add(48, last_c, range5_lo, last_c + 2 * risk)

    # 49. Breakdown + Retest
    if np.min(c[-6:-2]) < sup20 and abs(last_h - sup20) <= 0.5 * risk and last_c < sup20:
        add(49, last_c, sup20 + risk, last_c - 2 * risk)

    # 50. Three Black Crows
    if (
        c[-3] < o[-3]
        and c[-2] < o[-2]
        and last_c < last_o
        and last_c < c[-2] < c[-3]
        and all(df["BODY"].iloc[-3:] > 0.6 * risk)
    ):
        add(50, last_c, h[-3] + 0.3 * risk, last_c - 2 * risk)

    return matches
