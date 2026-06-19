# AI-Powered DCF Valuation Tool

A financial analysis tool that pulls live stock data, runs a 
discounted cash flow model, and generates institutional-quality 
bull/bear/base case narratives using Claude AI.

## What It Does

- Pulls live financials for any ticker using yfinance
- Calculates intrinsic value via a 5-year DCF model
- Generates a 4x4 sensitivity heatmap across WACC and growth rate scenarios
- Uses Claude API to write a sell-side analyst note with base, bull, and bear cases

## Tech Stack

- Python, Streamlit, yfinance, Plotly, Anthropic Claude API

## How to Run

pip install streamlit yfinance plotly anthropic pandas
streamlit run app.py

## Sample Output — Apple Inc. (AAPL)

| Metric | Value |
|---|---|
| Current Price | $311 |
| DCF Intrinsic Value | $179 |
| Upside/Downside | -42% |
| Free Cash Flow | $101.1B |

**Base case:** Valuation stretched beyond fundamentals at 27x FCF
**Bull case:** AI integration + services flywheel could justify ~$320
**Bear case:** Multiple compression risk puts fair value at $160–$180

## Key Concepts Demonstrated

- DCF modeling from first principles (FCF projection, WACC, terminal value)
- Sensitivity analysis across assumption ranges
- AI-generated equity research narrative
- Live data pipeline from public financial APIs
