import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import anthropic
import yfinance as yf
import os 

from dcf import get_company_data, simple_dcf, sensitivity_table

st.set_page_config(page_title="AI DCF Builder", layout="wide")

st.title("AI-Powered DCF Valuation Tool")
st.caption("Built with Python, yfinance, and Claude AI")

# ── Sidebar inputs ───────────────────────────────────────
with st.sidebar:
    st.header("Inputs")
    ticker      = st.text_input("Stock Ticker", value="AAPL").upper()
    wacc        = st.slider("WACC (%)",          5.0, 15.0, 7.5, 0.5) / 100
    growth      = st.slider("FCF Growth (%)",    1.0, 20.0, 6.0, 0.5) / 100
    terminal_g  = st.slider("Terminal Growth (%)", 1.0, 5.0, 3.0, 0.5) / 100
    api_key = st.text_input("Anthropic API Key", 
           value=os.environ.get("ANTHROPIC_API_KEY", ""), 
           type="password")
    run         = st.button("Run Analysis", type="primary")

if run:
    with st.spinner("Pulling financial data..."):
        data = get_company_data(ticker)
        intrinsic = simple_dcf(data, growth_rate=growth,
                               wacc=wacc, terminal_growth=terminal_g)
        upside = ((intrinsic - data["current_price"]) / data["current_price"]) * 100

    # ── Top metrics ──────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Current Price",   f"${data['current_price']:,.2f}")
    col2.metric("Intrinsic Value", f"${intrinsic:,.2f}")
    col3.metric("Upside/Downside", f"{upside:+.1f}%")
    col4.metric("Free Cash Flow",  f"${data['free_cash_flow']/1e9:.1f}B")

    signal_color = "green" if upside > 0 else "red"
    signal_text  = "UNDERVALUED" if upside > 0 else "OVERVALUED"
    st.markdown(f"### Verdict: :{signal_color}[{signal_text}]")

    # ── Sensitivity heatmap ──────────────────────────────
    st.subheader("Sensitivity Analysis")
    wacc_range   = [0.065, 0.075, 0.085, 0.095]
    growth_range = [0.04, 0.06, 0.08, 0.10]
    matrix = [[simple_dcf(data, growth_rate=g, wacc=w)
               for g in growth_range] for w in wacc_range]

    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=[f"g={g:.0%}" for g in growth_range],
        y=[f"WACC={w:.1%}" for w in wacc_range],
        colorscale="RdYlGn",
        text=[[f"${v:.0f}" for v in row] for row in matrix],
        texttemplate="%{text}",
        textfont={"size": 14},
    ))
    fig.update_layout(height=300, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

    # ── AI Narrative ─────────────────────────────────────
    if api_key:
        with st.spinner("Generating analyst note..."):
            client = anthropic.Anthropic(api_key=api_key)
            prompt = f"""
            You are a sell-side equity analyst. DCF output for {data['name']}:
            - Current Price: ${data['current_price']:.2f}
            - FCF: ${data['free_cash_flow']/1e9:.1f}B
            - Intrinsic Value: ${intrinsic:.2f}
            - Upside: {upside:+.1f}%
            - Assumptions: WACC {wacc:.1%}, growth {growth:.1%}, terminal {terminal_g:.1%}
            Write a sharp 3-paragraph analyst note: base case, bull case, bear case.
            """
            msg = client.messages.create(
                model="claude-opus-4-6",
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}]
            )
        response_text = msg.content[0].text
        response_text = response_text.replace("$", "\\$")
        st.markdown(response_text)
    else:
        st.info("Add your Anthropic API key in the sidebar to generate the AI narrative.")