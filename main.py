import requests
from datetime import datetime
import smtplib as s
from email.message import EmailMessage


def stock(symbol="TSLA"):
    """Fetch last two days' closing prices for the given stock symbol."""
    params = {
        "symbol": symbol,
        "interval": "60min",
        "adjusted": "true",
        "extended_hours": "false",
    }

    url = "https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&apikey=YOUR_ALPHA_KEY"
    r = requests.get(url, params=params)
    data = r.json()

    if "Time Series (60min)" not in data:
        print("No data found or API limit reached.")
        exit()

    ts = data["Time Series (60min)"]
    all_dates = sorted({t[:10] for t in ts}, reverse=True)[:2]

    last_close = {}
    for t in ts:
        d = t[:10]
        if d in all_dates:
            if d not in last_close or t > last_close[d]["timestamp"]:
                last_close[d] = {"timestamp": t, "close": float(ts[t]["4. close"])}

    return last_close, all_dates


def news(symbol):
    """Fetch top 3 recent news articles for the given stock symbol."""
    url = f"https://newsapi.org/v2/everything?q={symbol}&sortBy=publishedAt&apiKey=YOUR_NEWS_KEY"
    r = requests.get(url)
    d = r.json()

    top_three = d.get("articles", [])[:3]
    message = ""
    for a in top_three:
        message += (
            f"Source: {a['source']['name']}\n"
            f"Title: {a['title']}\n"
            f"Description: {a['description']}\n"
            f"URL: {a['url']}\n"
            + "-" * 50 + "\n"
        )
    mail(message, symbol)


def mail(message, symbol):
    """Send email alert with news content."""
    my_email = "your_email@gmail.com"
    password = "YOUR_APP_PASSWORD"

    msg = EmailMessage()
    msg["Subject"] = f"{symbol} stock price alert"
    msg["From"] = my_email
    msg["To"] = my_email
    msg.set_content(message)

    with s.SMTP("smtp.gmail.com", 587) as con:
        con.starttls()
        con.login(my_email, password)
        con.send_message(msg)


if __name__ == "__main__":
    symbol = input("Enter stock symbol (e.g., TSLA, AAPL): ").upper()
    last_close, last_two_days = stock(symbol)

    day_before_close = last_close[last_two_days[1]]["close"]
    yesterday_close = last_close[last_two_days[0]]["close"]

    percent_change = ((yesterday_close - day_before_close) / day_before_close) * 100
    print(f"{symbol} percent change: {round(percent_change, 2)}%")

    if percent_change >= 5:
        print("Price increased by 5% or more. Fetching news...")
        news(symbol)
    elif percent_change <= -5:
        print("Price decreased by 5% or more.")
    else:
        print("Price change less than 5%.")
