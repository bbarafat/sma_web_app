import numpy as np
import pandas as pd

def volatility_targeting(
        weights,
        returns,
        target_vol = 0.10,
        vol_window = 20,
        max_leverage = 1.5
):
    """
    Apply Portfolio level volatility targeting.

    Parameters
    ----------
    weights: Dataframe
        Daily portfolio weights after rebalancing
    returns: Dataframe
        Asset returns
    target_vol: float
        Annualized volatility target
    vol_window: int
        Rolling window for realized volatility estimation
    max_leverage: float
        Maximum allowed leverage

    Returns
    --------
    weights_scaled: Dataframe
        volatility targeted portfolio weights
    vol_scaler: Series
        Time series of volatility scaling factors
    """

    portfolio_returns = (weights * returns.loc[weights.index]).sum(axis=1)

    realized_vol = (
        portfolio_returns
        .rolling(vol_window)
        .std()
        *np.sqrt(252)
    ).shift(1)

    vol_scaler = target_vol / realized_vol
    vol_scaler = vol_scaler.clip(upper=max_leverage).fillna(0)

    weights_scaled = weights.mul(vol_scaler, axis=0)
    return weights_scaled, vol_scaler

