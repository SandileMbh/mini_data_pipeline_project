import requests
import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
import matplotlib.pyplot as plt

DB_NAME = 'crypto_data.db'
TABLE_NAME = 'crypto_prices'

# Email settings (replace with your own details)
EMAIL_SENDER = "sandilembhamali1@gmail.com"
EMAIL_PASSWORD = "your_password_here" # Use app password for Gmail
EMAIL_RECEIVER = "receiver@example.com"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# Step 1: Extract
def extract_data():
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "ids": "bitcoin,ethereum",
        "order": "market_cap_desc",
        "per_page": 2,
        "page": 1,
        "sparkline": "false"
    }
    response = requests.get(url, params=params)
    response.raise_for_status()
    print("Data extracted from CoinGecko API")
    return response.json()

# Step 2: Transform
def transform_data(data):
    df = pd.DataFrame(data, columns=['id', 'symbol', 'name', 'current_price', 'market_cap', 'price_change_percentage_24h'])
    df.rename(columns={
        "id": "cryptocurrency",
        "symbol": "ticker",
        "current_price": "price_usd",
        "market_cap": "market_cap_usd",
        "price_change_percentage_24h": "change_24h_pct"
    }, inplace=True)
    df["last_updated"] = datetime.utcnow()
    print("Data cleaned and transformed")
    return df

# Step 3: Load
def load_data(df):
    engine = create_engine(f"sqlite:///{DB_NAME}")
    df.to_sql(TABLE_NAME, engine, if_exists='append', index=False)
    print(f"Data appended to '{TABLE_NAME}' table in {DB_NAME}")


# Step 4: Alert if BTC drops more than 5%
def send_price_alert(df):
    btc_data = df[df["cryptocurrency"] == "bitcoin"].iloc[0]
    if btc_data["change_24h_pct"] <= -5:
        subject = "Bitcoin Price Drop Alert"
        body = (
            f"Bitcoin price dropped {btc_data['change_24h_pct']:.2f}% in the last 24 hours.\n"
            f"Current price: ${btc_data['price_usd']:,}\n"
            f"Market Cap: ${btc_data['market_cap_usd']:,}\n"
        )
        send_email(subject, body)
        print("Alert sent!")
    else:
        print("No alert triggered.")
    

def send_email(subject, body):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, msg.as_string())
    print("Email sent successfully")


# Step 5: Plot historical data
def plot_price_trends():
    engine = create_engine(f"sqlite:///{DB_NAME}")
    df = pd.read_sql(f"SELECT * FROM {TABLE_NAME}", engine)
    plt.figure(figsize=(8, 5))

    for coin in df["cryptocurrency"].unique():
        coin_df = df[df["cryptocurrency"] == coin]
        plt.plot(pd.to_datetime(coin_df["last_updated"]), coin_df["price_usd"], label=coin.title())

    plt.xlabel("Date")
    plt.ylabel("Price (USD)")
    plt.title("Crypto Price Trends Over Time")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig("crypto_price_trends.png")
    print("Price trends plotted and saved as 'crypto_price_trends.png'")


    # Orchestration
def run_pipeline():
    print("Starting Crypto ETL Pipeline...")
    raw_data = extract_data()
    clean_data = transform_data(raw_data)
    load_data(clean_data)
    send_price_alert(clean_data)
    plot_price_trends()
    print("Pipeline completed successfully!")

if __name__ == "__main__":
    run_pipeline()