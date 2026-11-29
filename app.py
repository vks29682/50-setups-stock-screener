import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from screener.indicators import add_indicators
from screener.scanner import DEFAULT_NIFTY50, scan_tickers
from screener.setups import SETUPS_CATALOG

st.set_page_config(page_title="50 Setups Stock Screener", layout="wide")
st.title("📈 50 Trading Setups Stock Screener")
st.caption("Automated scanner covering all 50 Price Action, Chart Pattern, SMC & Indicator Setups.")

with st.sidebar:
    st.header("Scanner Settings")
    watchlist_input = st.text_area(
        "Tickers (comma or newline separated, use .NS for NSE)",
        value=", ".join(DEFAULT_NIFTY50[:15]),
        height=140,
    )
    interval = st.selectbox("Timeframe", ["1d", "1h", "15m", "1wk"], index=0)
    period = st.selectbox("Lookback Period", ["6mo", "1y", "2y", "60d"], index=1)
    bias_filter = st.multiselect("Bias Filter", ["Bullish", "Bearish", "Breakout", "Reversal", "Neutral", "Trend"], default=["Bullish", "Bearish", "Breakout", "Reversal"])
    run_btn = st.button("🚀 Run Screener", type="primary", use_container_width=True)

if run_btn:
    tickers = [t.strip() for t in watchlist_input.replace("\n", ",").split(",") if t.strip()]
    with st.spinner(f"Scanning {len(tickers)} stocks across 50 setups..."):
        df_results = scan_tickers(tickers, period=period, interval=interval)

    if df_results.empty:
        st.warning("No active setups triggered on the latest candle for the selected watchlist.")
    else:
        if bias_filter:
            df_results = df_results[df_results["Bias"].isin(bias_filter)]
        st.success(f"Found {len(df_results)} active setup signals!")
        st.dataframe(df_results, use_container_width=True, hide_index=True)

        csv = df_results.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download Signals CSV", csv, "screener_signals.csv", "text/csv")

        st.subheader("Chart Preview")
        selected_ticker = st.selectbox("Inspect Ticker", df_results["Ticker"].unique())
        chart_df = add_indicators(yf.download(selected_ticker, period="6mo", interval=interval, progress=False))
        fig = go.Figure(
            data=[
                go.Candlestick(
                    x=chart_df.index,
                    open=chart_df["Open"],
                    high=chart_df["High"],
                    low=chart_df["Low"],
                    close=chart_df["Close"],
                    name=selected_ticker,
                ),
                go.Scatter(x=chart_df.index, y=chart_df["EMA_20"], name="EMA 20", line=dict(width=1.2)),
                go.Scatter(x=chart_df.index, y=chart_df["SMA_50"], name="SMA 50", line=dict(width=1.2)),
            ]
        )
        fig.update_layout(xaxis_rangeslider_visible=False, height=500, template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)

with st.expander("📚 View All 50 Supported Setups"):
    catalog_df = pd.DataFrame(
        [{"Setup #": k, "Name": v[0], "Bias": v[1], "Rule Logic": v[2]} for k, v in SETUPS_CATALOG.items()]
    )
    st.dataframe(catalog_df, use_container_width=True, hide_index=True)
