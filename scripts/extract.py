import os
import sys

import pandas as pd
import requests

API_URL = "https://api.coingecko.com/api/v3/coins/markets"
COINS = "bitcoin,ethereum,cardano,solana,ripple"
OUTPUT_PATH = "/opt/airflow/data/crypto_data.csv"


def fetch_crypto_data():
    params = {
        "vs_currency": "usd",
        "ids": COINS,
        "order": "market_cap_desc",
    }
    response = requests.get(API_URL, params=params, timeout=30)
    # Fail loudly so Airflow marks the task as failed and retries it
    response.raise_for_status()

    df = pd.DataFrame(response.json())
    if df.empty:
        raise ValueError("API returned no data")

    df = df[["id", "symbol", "current_price", "market_cap", "total_volume", "last_updated"]]
    print("Data fetched successfully!")
    return df


if __name__ == "__main__":
    try:
        df = fetch_crypto_data()
    except Exception as e:
        print(f"Extract failed: {e}")
        sys.exit(1)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Data saved successfully to {OUTPUT_PATH}")
    print(df.head())
