import os

import pandas as pd
from sqlalchemy import create_engine

USD_TO_SAR = 3.75  # SAR is pegged to the USD


def transform_data():
    engine = create_engine(os.environ["CRYPTO_DB_URL"])

    # Read the full price history, not just the latest batch
    df = pd.read_sql("SELECT * FROM crypto_prices ORDER BY last_updated", engine)

    df["price_category"] = df["current_price"].apply(lambda x: "High" if x > 1000 else "Low")
    df["market_cap_billions"] = df["market_cap"] / 1e9
    df["price_sar"] = df["current_price"] * USD_TO_SAR

    # crypto_analytics is a derived table, so it is rebuilt from history on every run
    df.to_sql("crypto_analytics", engine, if_exists="replace", index=False)
    print(f"Transformed {len(df)} rows into crypto_analytics.")


if __name__ == "__main__":
    transform_data()
