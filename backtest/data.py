import os
import pandas as pd
import yfinance as yf

def load_prices(
        tickers,
        start,
        end,
        min_coverage = 0.95,
        data_dir = "data"
):
    """
    Load adjusted close prices for ETFs
    Uses local parquet cache if available
    Drops ETFs with insufficient data
    """
    os.makedirs(data_dir, exist_ok=True)
    key = f"{'_'.join(sorted(tickers))}_{start}_{end}"
    path = os.path.join(data_dir, f"{key}.parquet")

    if os.path.exists(path):
        prices = pd.read_parquet(path)
    else:
        prices = yf.download(
            tickers,
            start = start,
            end = end,
            auto_adjust = True,
            progress = False
        )["Close"]
        prices.to_parquet(path)
    
    #Data cleanup
    coverage = prices.notna().mean()
    valid = coverage[coverage >= min_coverage].index.tolist()

    dropped = set(prices.columns) - set(valid)
    prices = prices[valid].dropna()

    return prices, dropped

