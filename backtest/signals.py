import pandas as pd

def trend_signal(prices, window):
    """
    Trend signal: 1 if price > SMA (window), else 0
    Shifted to avoid look ahead bias
    """
    sma = prices.rolling(window).mean()
    signal = (prices > sma).astype(int)
    signal = signal.shift(1)
    return signal.dropna()