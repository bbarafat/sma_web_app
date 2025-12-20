import pandas as pd

def weekly_rebalance(weights, returns):
    """
    Apply weekly rebalancing and forward-fill weights.
    """
    rebalance_dates = weights.resample("W-FRI").last().index
    weights_weekly = weights.loc[weights.index.intersection(rebalance_dates)]
    weights_daily = weights_weekly.reindex(returns.index).ffill().fillna(0)
    return weights_daily

def portfolio_returns(weights, returns):
    return (weights * returns.loc[weights.index]).sum(axis=1)