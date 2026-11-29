# 📈 50 Trading Setups Stock Screener

A Python + Streamlit stock screener implementing **all 50 classic Price Action, Chart Pattern, Smart Money Concepts (SMC), and Indicator trading setups** with automated **Entry, Stop Loss (SL), and Take Profit (TP)** levels.

## ✨ Supported 50 Setups
- **Breakout & Structure (1–6, 30–31, 48–49):** Breakout, Breakout+Retest, Support Bounce, Resistance Rejection, Trendline Breakout/Retest, BOS, CHoCH, Session Breakout, Breakdown+Retest.
- **Chart Patterns (7–18, 44–46):** Double Top/Bottom, Triple Bottom, Head & Shoulders, Inverse H&S, Ascending/Descending/Symmetrical Triangles, Bull/Bear Flags, Rising/Falling Wedges, Cup & Handle, Rounding Bottom, Channel Trading.
- **Candlestick Patterns (19–25, 47, 50):** Bullish/Bearish Engulfing, Pin Bar/Hammer, Shooting Star, Morning/Evening Star, Inside Bar Breakout, Three White Soldiers, Three Black Crows.
- **Smart Money Concepts / SMC (26–29, 32–36):** Fakeout, Liquidity Sweep, Order Block (OB), Fair Value Gap (FVG), Supply/Demand Zones, Range Trading, Higher Low / Lower High Entry.
- **Indicators & Momentum (37–43):** EMA Bounce, Golden Cross, Death Cross, RSI Bullish/Bearish Divergence, Bollinger Squeeze, Fibonacci 61.8% Retracement.

## 🚀 Quick Start (Local)

```bash
git clone https://github.com/<your-username>/50-setups-stock-screener.git
cd 50-setups-stock-screener
pip install -r requirements.txt
streamlit run app.py
```

## 💻 CLI Usage

```bash
python cli.py --tickers RELIANCE.NS TCS.NS HDFCBANK.NS --interval 1d --out signals.csv
```

## 🤖 Automated GitHub Actions Scan
This repository includes `.github/workflows/daily_scan.yml` which automatically scans NSE NIFTY stocks Monday–Friday after market close and uploads `signals.csv` as an artifact.

## ⚠️ Disclaimer
For educational and technical screening purposes only. Always apply proper risk management and position sizing.
