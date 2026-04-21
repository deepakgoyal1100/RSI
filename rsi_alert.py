import yfinance as yf
import pandas as pd
import requests

# 1. Telegram setup
BOT_TOKEN = "AAF4asOYSiP7Ip6PahWffeBv7oJ0DrmcvhA"
CHAT_ID = "1058053878"

def send_telegram_message(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": message}
    requests.post(url, data=data)

# 2. RSI calculation
def calculate_rsi(data, period=14):
    delta = data['Close'].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

# 3. Check RSI condition
def check_rsi(symbol, interval, label):
    try:
        df = yf.download(symbol, period="6mo", interval=interval)
        df['RSI'] = calculate_rsi(df)

        # Condition: RSI goes below 40 after being above 60
        df['Signal'] = (df['RSI'].shift(1) > 60) & (df['RSI'] < 40)

        if df['Signal'].iloc[-1]:
            send_telegram_message(f"{symbol} RSI dropped below 40 on {label} timeframe after being above 60")
    except Exception as e:
        print(f"Error with {symbol}: {e}")

# 4. Stock list (500+ symbols)
stock_list = [
    "RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS",
    # Add all your 500+ NSE symbols here
]

# 5. Run checks for each stock
for symbol in stock_list:
    check_rsi(symbol, "1d", "Daily")
    check_rsi(symbol, "1wk", "Weekly")
    check_rsi(symbol, "1mo", "Monthly")
