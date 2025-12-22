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
        try:
            url = f"https://stooq.com/q/d/l/?s={t.lower()}.us&i=d"
            df = pd.read_csv(url)
            
            # Check if DataFrame is empty
            if df.empty:
                print(f"Warning: No data returned for {t} from Stooq")
                continue
            
            # Handle different possible date column names
            date_col = None
            for col_name in ["Date", "date", "Data"]:  # "Data" is Polish for Date
                if col_name in df.columns:
                    date_col = col_name
                    break
            
            if date_col is None:
                print(f"Warning: No date column found for {t}. Columns: {df.columns.tolist()}")
                continue
            
            # Handle different possible close column names
            close_col = None
            for col_name in ["Close", "close", "Zamkniecie"]:  # "Zamkniecie" is Polish for Close
                if col_name in df.columns:
                    close_col = col_name
                    break
            
            if close_col is None:
                print(f"Warning: No close column found for {t}. Columns: {df.columns.tolist()}")
                continue
            
            df[date_col] = pd.to_datetime(df[date_col])
            df = df.set_index(date_col).sort_index()

            s = df[close_col]
            s.name = t 
            series.append(s)
            
        except Exception as e:
            print(f"Error loading {t} from Stooq: {str(e)}")
            continue

    if not series:
        raise ValueError("Failed to load any data from Stooq for any ticker")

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
    prices = None
    source = None
    
    for file in data_dir.glob("*.parquet"):
        parts = file.stem.split("_")
        file_tickers = sorted(parts[:-2])
        file_start, file_end = parts[-2], parts[-1]

        if file_tickers == tickers_sorted and file_start == start and file_end == end:
            prices = pd.read_parquet(file)
            source = "cache"
            break

    # Yahoo Finance
    if prices is None:
        try:
            data = yf.download(
                tickers_sorted,
                start=start,
                end=end,
                auto_adjust=True,
                progress=False
            )
            
            if not data.empty:
                if "Close" in data.columns:
                    prices = data["Close"]
                else:
                    prices = data
                source = "yahoo"
        except Exception as e:
            print(f"Yahoo Finance failed: {str(e)}")
            prices = None

    # Stooq fallback
    if prices is None or prices.empty:
        try:
            prices = load_prices_stooq(tickers_sorted, start, end)
            source = "stooq"
        except Exception as e:
            print(f"Stooq fallback failed: {str(e)}")
            raise ValueError(f"All data sources failed. Last error: {str(e)}")

    if isinstance(prices, pd.Series):
        prices = prices.to_frame()

    if isinstance(prices.columns, pd.MultiIndex):
        prices = prices["Close"]

    prices = prices.dropna(how="all")

    if prices.empty:
        raise ValueError("Price data empty after all sources.")

    # Save to cache
    fname = f"{'_'.join(tickers_sorted)}_{start}_{end}.parquet"
    prices.to_parquet(data_dir / fname)

    dropped = set(tickers_sorted) - set(prices.columns)

    return prices, dropped, source