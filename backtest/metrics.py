import numpy as np
import pandas as pd

def drawdown(equity):
    return equity / equity.cummax() - 1

def perf_stats(returns, equity):
    ann = 252
    return pd.Series({
        "CAGR": equity.iloc[-1]**(ann/ len(equity)) - 1,
        "Volatility": returns.std() * np.sqrt(ann),
        "Sharpe": returns.mean()/ returns.std() * np.sqrt(ann),
        "Max Drawdown": drawdown(equity).min()
    })