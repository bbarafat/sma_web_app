import pandas as pd
from .data import load_prices
from .signals import trend_signal
from .weights import signal_to_weights
from .portfolio import weekly_rebalance, portfolio_returns
from .costs import apply_transaction_costs
from .risk import volatility_targeting
from .metrics import perf_stats, drawdown

def run_backtest(
    tickers,
    start,
    end,
    ma_window=100,
    cost_per_turnover=0.001,
    target_vol = 0.10,
    vol_window = 20,
    max_leverage = 1.5
):
    """
    Run full multi-etf trend following backtest
    - weekly rebalancing
    - transaction costs
    - volatility targeting
    """

    # Data
    prices, dropped, source = load_prices(tickers,start,end)
    if prices.empty or prices.shape[1] == 0:
        raise ValueError(
        "No valid price data available. "
        "This is likely due to rate limiting or missing ETF data."
    )
    returns = prices.pct_change().dropna()

    #Buy and hold benchmark
    bh_weights = pd.DataFrame(
        1 / returns.shape[1],
        index = returns.index,
        columns = returns.columns
    )
    bh_returns = portfolio_returns(bh_weights, returns)
    bh_equity = (1 + bh_returns).cumprod()

    #Strategy
    signal = trend_signal(prices, ma_window)
    base_weights = signal_to_weights(signal)
    weights_rebalanced = weekly_rebalance(base_weights, returns)

    #volatility targeting
    weights_vol, vol_scaler = volatility_targeting(
        weights_rebalanced,
        returns,
        target_vol=target_vol,
        vol_window=vol_window,
        max_leverage=max_leverage
    )

    #Strategy returns
    strat_returns = portfolio_returns(weights_vol, returns)

    #Transaction costs
    strat_returns_net, turnover = apply_transaction_costs(
        weights_vol,
        strat_returns,
        cost_per_turnover
    )
    strat_equity = (1 + strat_returns_net).cumprod()

    #Metrics
    stats = pd.concat(
        [
            perf_stats(bh_returns.loc[strat_equity.index], bh_equity.loc[strat_equity.index]),
            perf_stats(strat_returns_net, strat_equity)
        ],
        axis = 1
    )
    stats.columns = ["Buy and Hold", "Strategy"]

    return {
        "prices": prices,
        "returns": returns,
        "bh_equity": bh_equity,
        "strategy_equity": strat_equity,
        "strategy_returns": strat_returns_net,
        "weights": weights_vol,
        "turnover": turnover,
        "vol_scaler": vol_scaler,
        "stats": stats,
        "dropped_tickers": dropped,
        "drawdown": drawdown(strat_equity),
        "data source": source
    }