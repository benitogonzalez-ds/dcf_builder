import yfinance as yf
import pandas as pd
import anthropic
import os

TICKER = "AAPL"

def get_company_data(ticker):
    stock = yf.Ticker(ticker)
    info  = stock.info
    data = {
        "name":               info.get("longName",          "N/A"),
        "current_price":      info.get("currentPrice",      0),
        "free_cash_flow":     info.get("freeCashflow",      0),
        "shares_outstanding": info.get("sharesOutstanding", 0),
        "total_debt":         info.get("totalDebt",         0),
        "cash":               info.get("totalCash",         0),
        "beta":               info.get("beta",              1.0),
    }
    return data

def simple_dcf(data, growth_rate=0.06, wacc=0.075, terminal_growth=0.03, years=5):
    fcf = data["free_cash_flow"]
    total_pv = 0
    for year in range(1, years + 1):
        future_fcf    = fcf * (1 + growth_rate) ** year
        present_value = future_fcf / (1 + wacc) ** year
        total_pv     += present_value
    terminal_fcf   = fcf * (1 + growth_rate) ** years
    terminal_value = terminal_fcf * (1 + terminal_growth) / (wacc - terminal_growth)
    pv_terminal    = terminal_value / (1 + wacc) ** years
    firm_value     = total_pv + pv_terminal
    net_debt       = data["total_debt"] - data["cash"]
    equity_value   = firm_value - net_debt
    intrinsic_value = equity_value / data["shares_outstanding"]
    return intrinsic_value

def sensitivity_table(data):
    wacc_range   = [0.065, 0.075, 0.085, 0.095]
    growth_range = [0.04, 0.06, 0.08, 0.10]

    print("\n  Sensitivity Table — Intrinsic Value by WACC vs Growth Rate")
    print(f"  {'':10}", end="")
    for g in growth_range:
        print(f"  g={g:.0%}  ", end="")
    print()

    for w in wacc_range:
        print(f"  WACC={w:.1%} ", end="")
        for g in growth_range:
            val = simple_dcf(data, growth_rate=g, wacc=w)
            print(f"  ${val:>6.0f}  ", end="")
        print()
    print()
    
def generate_ai_narrative(data, intrinsic_value):
    current_price = data["current_price"]
    upside = ((intrinsic_value - current_price) / current_price) * 100
    
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))
    
    prompt = f"""
    You are a sell-side equity analyst. A DCF model has produced the following output for {data['name']}:

    - Current Stock Price: ${current_price:.2f}
    - Free Cash Flow (TTM): ${data['free_cash_flow']/1e9:.1f}B
    - Net Debt: ${(data['total_debt'] - data['cash'])/1e9:.1f}B
    - DCF Intrinsic Value: ${intrinsic_value:.2f}
    - Upside/Downside vs Current Price: {upside:+.1f}%
    - Assumptions: WACC 7.5%, FCF growth 6%, terminal growth 3%

    Write a concise 3-paragraph analyst note with:
    1. Base case: what the DCF implies and whether the stock looks fairly valued
    2. Bull case: what would have to be true for the stock to be worth significantly more
    3. Bear case: the key risks that could make the stock worth significantly less
    
    Keep it sharp and professional. No fluff.
    """
    
    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}]
    )
    
    print("\n" + "="*40)
    print("  AI Analyst Narrative")
    print("="*40)
    print(message.content[0].text)
    print("="*40 + "\n")

if __name__ == "__main__":
    data = get_company_data(TICKER)
    print(f"\n{'='*40}")
    print(f"  DCF Analysis: {data['name']}")
    print(f"{'='*40}")
    print(f"  Current Price:    ${data['current_price']:,.2f}")
    print(f"  Free Cash Flow:   ${data['free_cash_flow']/1e9:,.1f}B")
    print(f"  Net Debt:         ${(data['total_debt']-data['cash'])/1e9:,.1f}B")
    intrinsic = simple_dcf(data)
    print(f"\n  Intrinsic Value:  ${intrinsic:,.2f}")
    upside = ((intrinsic - data['current_price']) / data['current_price']) * 100
    signal = "UNDERVALUED" if upside > 0 else "OVERVALUED"
    print(f"  Upside/Downside:  {upside:+.1f}%  ->  {signal}")
    print(f"{'='*40}\n")
    sensitivity_table(data)
    generate_ai_narrative(data, intrinsic)

