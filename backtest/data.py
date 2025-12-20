import pandas as pd
import yfinance as yf
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_prices_stooq(tickers, start, end):
    """
    Load daily close prices from Stooq (fallback source).
    """
    series = []

    for t in tickers:
        url = f"https://stooq.com/q/d/l/?s={t.lower()}.us&i=d"
        df = pd.read_csv(url)

        df["Date"] = pd.to_datetime(df["Date"])
        df = df.set_index("Date").sort_index()

        s = df["Close"]
        s.name = t
        series.append(s)

    prices = pd.concat(series, axis=1)
    prices = prices.loc[start:end]
    prices = prices.dropna(how="all")

    return prices


def load_prices(
    tickers,
    start,
    end,
    data_dir=None,
):
    """
    Load ETF prices with the following priority:
    1. Local parquet cache
    2. Yahoo Finance
    3. Stooq (fallback)

    Returns
    -------
    prices : DataFrame
    dropped : set
    source : str  ('cache', 'yahoo', or 'stooq')
    """
    if data_dir is None:
        data_dir = PROJECT_ROOT / "data"

    data_dir.mkdir(exist_ok=True)

    tickers_sorted = sorted([t.upper() for t in tickers])
    start = str(start)
    end = str(end)

    # Cache lookup
    
    for file in data_dir.glob("*.parquet"):
        parts = file.stem.split("_")
        file_tickers = sorted(parts[:-2])
        file_start, file_end = parts[-2], parts[-1]

        if file_tickers == tickers_sorted and file_start == start and file_end == end:
            prices = pd.read_parquet(file)
            source = "cache"
            break
    else:
        prices = None
        source = None

    
    if prices is None:
        try:
            prices = yf.download(
                tickers_sorted,
                start=start,
                end=end,
                auto_adjust=True,
                progress=False
            )["Close"]
            source = "yahoo"
        except Exception:
            prices = None

    # Stooq fallback
    
    if prices is None or prices.empty:
        prices = load_prices_stooq(tickers_sorted, start, end)
        source = "stooq"

    if isinstance(prices, pd.Series):
        prices = prices.to_frame()

    if isinstance(prices.columns, pd.MultiIndex):
        prices = prices["Close"]

    prices = prices.dropna(how="all")

    if prices.empty:
        raise ValueError("Price data empty after all sources.")

    
    fname = f"{'_'.join(tickers_sorted)}_{start}_{end}.parquet"
    prices.to_parquet(data_dir / fname)

    dropped = set(tickers_sorted) - set(prices.columns)

    return prices, dropped, source
