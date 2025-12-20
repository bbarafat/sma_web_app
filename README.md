# SMA_web_app
This project implements an SMA strategy and compares it against buy and hold. It deploys the final results as a streamlit webapp that visualises the growth of the portfolio against buy and hold

# Inspiration 
- This project was undertaken to implement knowledge learned from my course in algorithmic trading from UDEMY. The course was taught by Alexander Hangmann, and some of the code structure and ideas were from his examples and teachings.
- The streamlit webapp deployment was inspired by various online tutorials and chatGPT suggestions.
- ChatGPT was also used to help debug and reinforce some of the code.

# ETF Trend-Following Strategy (Streamlit App)

A multi-ETF trend-following strategy with:
- Weekly rebalancing
- Transaction costs (bps per turnover)
- Portfolio-level volatility targeting
- Visual comparison vs equal-weight buy & hold
- Rolling metrics and parameter sensitivity analysis

## Demo
Deployed on Streamlit Community Cloud (https://smawebapp.streamlit.app/).

## Strategy Summary
- **Universe:** User-selected ETFs
- **Signal:** Long when price > moving average (SMA)
- **Rebalancing:** Weekly (Friday close)
- **Weights:** Equal-weight across ETFs with active signals (cash otherwise)
- **Risk overlay:** Volatility targeting at the portfolio level
- **Costs:** Proportional to turnover (user-defined bps)

## How to Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

Or

```bash
conda env create -f environment.yml
conda activate sma_web_app
streamlit run app.py
```

### Notes on Data
	•	The app uses a local parquet cache in data/.
	•	If Yahoo Finance is rate-limited, the loader can fall back to Stooq (daily close prices).
	•	Cached data is not committed to git.

### Interpreting Results
	•	Equity curve: growth of $1 invested.
	•	Drawdown: peak-to-trough decline (risk/stress).
	•	CAGR: annualized growth rate.
	•	Volatility: annualized standard deviation of returns.
	•	Sharpe: risk-adjusted return (higher is better, but context matters).
	•	Max Drawdown: worst historical drawdown.

### Deployment
	•	Push the repo to GitHub.
	•	Deploy on Streamlit Community Cloud with app.py as the entry point.
	•	Use Cloud logs and analytics to monitor usage and troubleshoot.