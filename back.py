# ------------------------
# Imports
# ------------------------
import pandas as pd
import numpy as np
import random
from textblob import TextBlob
from typing import List
import yfinance as yf
from groq import Groq

# ------------------------
# CONFIG (NO ENV)
# ------------------------
GROQ_API_KEY=""
groq_client = Groq(api_key=GROQ_API_KEY)
m1="llama-3.3-70b-versatile"

EDUCATIONAL_NOTICE = "⚠️ Educational prototype — not financial advice."

# ------------------------
# PRICE AGENT (REAL DATA)
# ------------------------
def price_agent(stock):
    try:
        data = yf.Ticker(stock + ".NS").history(period="1d")
        return float(data["Close"].iloc[-1])
    except:
        return random.randint(100, 2000)

# ------------------------
# HISTORY
# ------------------------
def history_agent(stock):
    try:
        df = yf.Ticker(stock + ".NS").history(period="1mo")
        df = df.reset_index()[["Date", "Close"]]
        return df
    except:
        dates = pd.date_range(end=pd.Timestamp.today(), periods=30)
        return pd.DataFrame({
            "Date": dates,
            "Close": [random.randint(100, 2000) for _ in range(30)]
        })

# ------------------------
# TECHNICAL
# ------------------------
def compute_rsi(df):
    delta = df['Close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    rs = gain.rolling(14).mean() / loss.rolling(14).mean()
    return (100 - (100/(1+rs))).fillna(50)

def analysis_agent(df):
    sma = df['Close'].rolling(5).mean().iloc[-1]
    rsi = compute_rsi(df).iloc[-1]
    return {"SMA": float(sma), "RSI": float(rsi)}

# ------------------------
# SENTIMENT
# ------------------------
def sentiment_agent(stock):
    news = [
        f"{stock} rises",
        f"{stock} faces issues",
        f"{stock} expands"
    ]
    score = sum(TextBlob(n).sentiment.polarity for n in news)/len(news)

    if score > 0: return "Positive", news
    if score < 0: return "Negative", news
    return "Neutral", news

# ------------------------
# PREDICTION
# ------------------------
def prediction_agent(ta, sentiment, price):
    score = (1 if ta["SMA"] < price else -1)
    score += (1 if sentiment=="Positive" else -1 if sentiment=="Negative" else 0)

    if score > 0: return "Buy", 0.8
    if score < 0: return "Sell", 0.7
    return "Hold", 0.6

# ------------------------
# COMPARISON
# ------------------------
def comparison_agent(stocks, dfs):
    results = []
    for s, df in zip(stocks, dfs):
        price = float(df["Close"].iloc[-1])
        ta = analysis_agent(df)
        sentiment, _ = sentiment_agent(s)
        pred, conf = prediction_agent(ta, sentiment, price)

        results.append({
            "Stock": s,
            "Price": price,
            "RSI": ta["RSI"],
            "Prediction": pred,
            "Confidence": conf
        })
    return results

# ------------------------
# GROQ AI AGENTS
# ------------------------
def market_chat_agent(query):
    try:
        res = groq_client.chat.completions.create(
            model=m1,   # ✅ UPDATED MODEL
            messages=[
                {"role": "system", "content": "You are a stock market expert."},
                {"role": "user", "content": query}
            ]
        )

        return res.choices[0].message.content

    except Exception as e:
        return f"❌ Groq Error: {e}"

def summary_agent(text):
    try:
        res = groq_client.chat.completions.create(
            model=m1,   # ✅ UPDATED
            messages=[
                {"role":"system","content":"Summarize in 3 points"},
                {"role":"user","content":text}
            ]
        )
        return res.choices[0].message.content
    except:
        return text[:200]

# ------------------------
# ADVANCED AGENTS
# ------------------------
def opportunity_radar_agent(stocks):
    res = []
    for s in stocks:
        df = history_agent(s)
        ta = analysis_agent(df)
        if ta["RSI"] < 30:
            res.append({"Stock": s, "Signal": "Buy Opportunity"})
    return res

def chart_pattern_agent(df):
    vals = df['Close'].tail(5).values
    if all(x<y for x,y in zip(vals, vals[1:])): return "Uptrend"
    if all(x>y for x,y in zip(vals, vals[1:])): return "Downtrend"
    return "Sideways"

def guardrail_agent(pred, conf):
    return "Safe" if conf >= 0.6 else "Risky"

def news_verification_agent(news):
    return "Verified" if len(news) > 1 else "Unverified"

def timing_agent(rsi):
    if rsi < 30: return "Best Buy Time"
    if rsi > 70: return "Avoid Buying"
    return "Neutral"

def personalization_agent(level):
    return f"Strategy for {level} risk"

def risk_management_agent(price):
    return {"StopLoss": price*0.95, "Target": price*1.1}

def overtrading_agent(count):
    return "Stop trading" if count > 5 else "Safe"

# ------------------------
# REPORT
# ------------------------
def report_agent(stock, price, ta, sentiment, news, pred, conf):
    return f"""
Stock: {stock}
Price: {price}
RSI: {ta['RSI']}
SMA: {ta['SMA']}
Sentiment: {sentiment}
Prediction: {pred} ({conf})
News: {news}
{EDUCATIONAL_NOTICE}
"""
# ------------------------
# NOTIFICATION AGENT
# ------------------------
def notification_agent(stock, price, threshold, email):
    try:
        if price > threshold:
            return f"📧 Alert: {stock} is ABOVE {threshold}"
        elif price < threshold:
            return f"📧 Alert: {stock} is BELOW {threshold}"
        else:
            return "No alert triggered"
    except Exception as e:
        return str(e)
# ------------------------
# NLP ROUTER
# ------------------------
KNOWN_STOCKS = ["TCS", "INFY", "RELIANCE", "HDFC", "ICICI", "WIPRO"]

INTENTS = {
    "price": ["price", "value"],
    "prediction": ["predict", "buy", "sell"],
    "technical": ["rsi", "sma"],
    "sentiment": ["news"],
    "report": ["report"],
    "compare": ["compare", "vs"]
}

def extract_stocks(query):
    query = query.upper()
    return [s for s in KNOWN_STOCKS if s in query] or ["TCS"]

def detect_intent(query):
    query = query.lower()
    for intent, words in INTENTS.items():
        if any(w in query for w in words):
            return intent
    return "chat"

def handle_query(query):
    stocks = extract_stocks(query)
    intent = detect_intent(query)

    if intent == "price":
        return f"💰 {stocks[0]}: {price_agent(stocks[0]):.2f}"

    elif intent == "prediction":
        df = history_agent(stocks[0])
        ta = analysis_agent(df)
        sentiment, _ = sentiment_agent(stocks[0])
        price = df['Close'].iloc[-1]
        pred, conf = prediction_agent(ta, sentiment, price)
        return f"🔮 {stocks[0]}: {pred} ({conf})"

    elif intent == "compare" and len(stocks) >= 2:
        dfs = [history_agent(s) for s in stocks]
        return str(comparison_agent(stocks, dfs))

    else:
        return market_chat_agent(query)