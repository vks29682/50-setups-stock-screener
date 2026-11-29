import argparse
from screener.scanner import DEFAULT_NIFTY50, scan_tickers


def main():
    parser = argparse.ArgumentParser(description="Run 50 Trading Setups Stock Screener")
    parser.add_argument("--tickers", nargs="+", default=DEFAULT_NIFTY50, help="List of stock tickers")
    parser.add_argument("--period", default="1y", help="Data lookback period (e.g. 6mo, 1y)")
    parser.add_argument("--interval", default="1d", help="Candle interval (e.g. 1d, 1h)")
    parser.add_argument("--out", default="signals.csv", help="Output CSV path")
    args = parser.parse_args()

    df = scan_tickers(args.tickers, period=args.period, interval=args.interval)
    if df.empty:
        print("No setups matched today.")
    else:
        print(df.to_string(index=False))
        df.to_csv(args.out, index=False)
        print(f"\nSaved {len(df)} signals to {args.out}")


if __name__ == "__main__":
    main()
