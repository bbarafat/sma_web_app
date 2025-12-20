import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from backtest.engine import run_backtest


# Page config

st.set_page_config(
    page_title="ETF Trend Strategy vs Buy & Hold",
    layout="wide"
)

st.title("ETF Trend-Following Strategy")
st.caption("Weekly rebalancing • Volatility targeting • Transaction costs")


# Sidebar — user controls

with st.sidebar:
    st.header("Strategy Parameters")

    tickers = st.text_input(
        "ETFs (comma-separated)",
        value="SPY,QQQ,TLT"
    )

    start_date = st.date_input("Start date", pd.to_datetime("2015-01-01"))
    end_date = st.date_input("End date", pd.to_datetime("2025-01-01"))

    ma_window = st.slider(
        "Moving average window",
        min_value=20,
        max_value=300,
        value=100,
        step=10
    )

    target_vol = st.slider(
        "Target volatility (annual)",
        min_value=0.05,
        max_value=0.30,
        value=0.10,
        step=0.01
    )

    cost_bps = st.slider(
        "Transaction cost (bps)",
        min_value=0,
        max_value=50,
        value=10,
        step=1
    )

    st.markdown("---")
    st.subheader("Sensitivity Analysis")
    do_sensitivity = st.checkbox("Run MA window sensitivity")
    ma_min = st.slider("MA min", 20, 200, 50, step=10)
    ma_max = st.slider("MA max", 100, 400, 200, step=10)
    ma_step = st.slider("MA step", 10, 50, 25, step=5)

    run_button = st.button("Run backtest")


# Cached runner

@st.cache_data(show_spinner=True)
def run_cached_backtest(
    tickers, start, end, ma_window, cost_bps, target_vol
):
    return run_backtest(
        tickers=tickers,
        start=start,
        end=end,
        ma_window=ma_window,
        cost_per_turnover=cost_bps / 10_000,
        target_vol=target_vol
    )


@st.cache_data(show_spinner=True)
def run_sensitivity(
    tickers, start, end, ma_values, cost_bps, target_vol
):
    rows = []
    for w in ma_values:
        res = run_backtest(
            tickers=tickers,
            start=start,
            end=end,
            ma_window=w,
            cost_per_turnover=cost_bps / 10_000,
            target_vol=target_vol
        )
        s = res["stats"]["Strategy"]
        rows.append({
            "MA Window": w,
            "CAGR": s["CAGR"],
            "Volatility": s["Volatility"],
            "Sharpe": s["Sharpe"],
            "Max Drawdown": s["Max Drawdown"],
        })
    return pd.DataFrame(rows)



# Main

if run_button:
    ticker_list = [t.strip().upper() for t in tickers.split(",") if t.strip()]

    with st.spinner("Running backtest..."):
        results = run_cached_backtest(
            tickers=ticker_list,
            start=str(start_date),
            end=str(end_date),
            ma_window=ma_window,
            cost_bps=cost_bps,
            target_vol=target_vol
        )

    
    # Tabs
    
    tab_overview, tab_rolling, tab_exposure, tab_sensitivity, tab_methodology = st.tabs(
        ["Overview", "Rolling Metrics", "Exposure", "Sensitivity", "Methodology"]
    )

    
    # Overview
    
    with tab_overview:
        st.success(f"Data source: **{results['data source']}**")

        if results["dropped_tickers"]:
            st.warning(
                f"Dropped ETFs due to missing data: "
                f"{', '.join(results['dropped_tickers'])}"
            )

        st.subheader("Equity Curve")

        equity_df = pd.DataFrame({
            "Buy & Hold": results["bh_equity"],
            "Strategy": results["strategy_equity"]
        })

        fig_equity = px.line(
            equity_df,
            title="Strategy vs Buy & Hold",
            labels={"value": "Equity", "index": "Date"}
        )
        st.plotly_chart(fig_equity, use_container_width=True)

        st.subheader("Drawdown")

        dd_df = pd.DataFrame({
            "Strategy Drawdown": results["drawdown"]
        })

        fig_dd = px.line(
            dd_df,
            title="Strategy Drawdown",
            labels={"value": "Drawdown", "index": "Date"}
        )
        st.plotly_chart(fig_dd, use_container_width=True)

        st.subheader("Performance Metrics")
        st.dataframe(
            results["stats"].style.format("{:.2%}"),
            use_container_width=True
        )

   # Rolling Metrics
    
    with tab_rolling:
        st.subheader("Rolling Volatility & Sharpe (63 trading days)")

        r = results["strategy_returns"]
        roll = 63

        rolling_vol = r.rolling(roll).std() * np.sqrt(252)
        rolling_sharpe = (
            r.rolling(roll).mean() /
            r.rolling(roll).std()
        ) * np.sqrt(252)

        df_roll = pd.DataFrame({
            "Rolling Volatility": rolling_vol,
            "Rolling Sharpe": rolling_sharpe
        })

        fig_roll = px.line(
            df_roll,
            title="Rolling Risk & Risk-Adjusted Return",
            labels={"value": "Metric", "index": "Date"}
        )
        st.plotly_chart(fig_roll, use_container_width=True)

    #Exposure Over Time
    
    with tab_exposure:
        st.subheader("Portfolio Gross Exposure")

        exposure = results["weights"].sum(axis=1)

        fig_exp = px.line(
            exposure,
            title="Gross Exposure Over Time",
            labels={"value": "Gross Exposure", "index": "Date"}
        )
        st.plotly_chart(fig_exp, use_container_width=True)

        st.metric(
            "Average Gross Exposure",
            f"{exposure.mean():.2f}"
        )

   #Parameter Sensitivity
    
    with tab_sensitivity:
        if do_sensitivity:
            st.subheader("MA Window Sensitivity")

            ma_values = list(range(ma_min, ma_max + 1, ma_step))
            sens_df = run_sensitivity(
                ticker_list,
                str(start_date),
                str(end_date),
                ma_values,
                cost_bps,
                target_vol
            )

            fig_sens = px.line(
                sens_df,
                x="MA Window",
                y="Sharpe",
                title="Sharpe Ratio vs MA Window"
            )
            st.plotly_chart(fig_sens, use_container_width=True)

            st.dataframe(
                sens_df.style.format({
                    "CAGR": "{:.2%}",
                    "Volatility": "{:.2%}",
                    "Sharpe": "{:.2f}",
                    "Max Drawdown": "{:.2%}",
                }),
                use_container_width=True
            )
        else:
            st.info("Enable sensitivity analysis from the sidebar.")

    # Methodology
    
    with tab_methodology:
        st.markdown(
            """
### Strategy Overview
- **Universe:** User-selected ETFs  
- **Signal:** Long when price > moving average  
- **Rebalancing:** Weekly (Friday close)  
- **Positioning:** Equal-weight across active ETFs  
- **Risk Management:** Portfolio-level volatility targeting  
- **Costs:** Proportional to turnover (bps per rebalance)

### Notes
- Signals are lagged to avoid look-ahead bias.
- Volatility targeting uses rolling realized volatility.
- When no signals are active, the portfolio holds cash.
"""
        )

else:
    st.info("Adjust parameters and click **Run backtest**.")