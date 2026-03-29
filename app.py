# ------------------------
# Imports
# ------------------------
import streamlit as st
import pandas as pd

from back import (
    handle_query,
    history_agent,
    analysis_agent,
    sentiment_agent,
    prediction_agent,
    report_agent,
    comparison_agent,

    # NEW AGENTS
    opportunity_radar_agent,
    chart_pattern_agent,
    market_chat_agent,
    notification_agent,
    summary_agent,
    guardrail_agent,
    news_verification_agent,
    timing_agent,
    personalization_agent,
    risk_management_agent,
    overtrading_agent
)

# ------------------------
# Page Config
# ------------------------
st.set_page_config(page_title="AI Trading Assistant", layout="wide")

st.title("🚀 AI Multi-Agent Trading System")
st.caption("⚠️ Educational prototype — not financial advice")

# ------------------------
# Sidebar
# ------------------------
mode = st.sidebar.radio(
    "Select Mode",
    ["Chat Mode", "Advanced Dashboard"]
)

# ------------------------
# CHAT MODE
# ------------------------
if mode == "Chat Mode":

    st.subheader("💬 Market Chat AI")

    query = st.text_input("Ask anything about market")

    if st.button("Ask"):
        if query:
            with st.spinner("Thinking..."):
                response = market_chat_agent(query)
            st.success(response)
        else:
            st.warning("Enter a query")

# ------------------------
# DASHBOARD MODE
# ------------------------
else:

    stock = st.text_input("Enter Stock", "TCS").upper()

    col1, col2, col3 = st.columns(3)

    # ---------------- PRICE ----------------
    with col1:
        if st.button("💰 Price"):
            res = handle_query(f"price {stock}")
            st.success(res)

    # ---------------- TECHNICAL ----------------
    with col2:
        if st.button("📊 Technical"):
            df = history_agent(stock)
            ta = analysis_agent(df)

            st.metric("SMA", f"{ta['SMA']:.2f}")
            st.metric("RSI", f"{ta['RSI']:.2f}")

            st.line_chart(df.set_index("Date")["Close"])

    # ---------------- SENTIMENT ----------------
    with col3:
        if st.button("📰 Sentiment"):
            sentiment, news = sentiment_agent(stock)

            st.write("Sentiment:", sentiment)
            for n in news:
                st.write("-", n)

            st.write(news_verification_agent(news))

    # ---------------- SECOND ROW ----------------
    c1, c2, c3 = st.columns(3)

    # Prediction
    with c1:
        if st.button("🔮 Prediction"):
            df = history_agent(stock)
            ta = analysis_agent(df)
            sentiment, _ = sentiment_agent(stock)
            price = df['Close'].iloc[-1]

            pred, conf = prediction_agent(ta, sentiment, price)

            st.success(f"{pred} ({conf})")
            st.write(guardrail_agent(pred, conf))

    # Report
    with c2:
        if st.button("📄 Report"):
            df = history_agent(stock)
            ta = analysis_agent(df)
            sentiment, news = sentiment_agent(stock)
            price = df['Close'].iloc[-1]
            pred, conf = prediction_agent(ta, sentiment, price)

            report = report_agent(stock, price, ta, sentiment, news, pred, conf, df)

            st.text_area("Report", report, height=250)
            st.write(summary_agent(report))

    # Risk
    with c3:
        if st.button("⚠️ Risk"):
            df = history_agent(stock)
            price = df['Close'].iloc[-1]

            risk = risk_management_agent(price)
            st.write(risk)

    # ---------------- THIRD ROW ----------------
    c4, c5, c6 = st.columns(3)

    # Opportunity Radar
    with c4:
        if st.button("🎯 Opportunities"):
            stocks = ["TCS", "INFY", "RELIANCE"]
            res = opportunity_radar_agent(stocks)
            st.write(res)

    # Chart Pattern
    with c5:
        if st.button("📉 Pattern"):
            df = history_agent(stock)
            pattern = chart_pattern_agent(df)
            st.write(pattern)

    # Timing
    with c6:
        if st.button("⏱️ Timing"):
            df = history_agent(stock)
            ta = analysis_agent(df)
            st.write(timing_agent(ta["RSI"]))

    # ---------------- EXTRA ----------------
    st.markdown("---")

    # Personalization
    risk_level = st.selectbox("Risk Level", ["low", "medium", "high"])
    st.write(personalization_agent(risk_level))

    # Overtrading
    trades = st.slider("Trades Today", 0, 10, 2)
    st.write(overtrading_agent(trades))

    # Notification
    threshold = st.number_input("Alert Price", value=1000)
    if st.button("🔔 Set Alert"):
        df = history_agent(stock)
        price = df['Close'].iloc[-1]
        st.write(notification_agent(stock, price, threshold))

    # Comparison
    st.markdown("---")
    st.subheader("📊 Compare Stocks")

    stocks = st.text_input("Enter stocks", "TCS, INFY").split(",")
    if st.button("Compare"):
        dfs = [history_agent(s.strip()) for s in stocks]
        result = comparison_agent(stocks, dfs)
        st.dataframe(pd.DataFrame(result))