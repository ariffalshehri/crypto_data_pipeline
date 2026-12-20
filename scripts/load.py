import os
import sys

import pandas as pd
from sqlalchemy import create_engine, text

FILE_PATH = "/opt/airflow/data/crypto_data.csv"


def load_data_to_postgres():
    if not os.path.exists(FILE_PATH):
        raise FileNotFoundError(f"Data file not found: {FILE_PATH}")

    df = pd.read_csv(FILE_PATH)
    df["last_updated"] = pd.to_datetime(df["last_updated"], utc=True)

    engine = create_engine(os.environ["CRYPTO_DB_URL"])

    # 1) Land the new batch in a staging table
    df.to_sql("crypto_prices_staging", engine, if_exists="replace", index=False)

    with engine.begin() as conn:
        # 2) The history table is created once and only ever appended to
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS crypto_prices (
                id             TEXT,
                symbol         TEXT,
                current_price  DOUBLE PRECISION,
                market_cap     BIGINT,
                total_volume   BIGINT,
                last_updated   TIMESTAMPTZ,
                ingested_at    TIMESTAMPTZ DEFAULT now()
            )
        """))

        # 3) Append only rows we don't already have, so re-running a day
        #    does not create duplicates
        result = conn.execute(text("""
            INSERT INTO crypto_prices (id, symbol, current_price, market_cap, total_volume, last_updated)
            SELECT s.id, s.symbol, s.current_price, s.market_cap, s.total_volume, s.last_updated
            FROM crypto_prices_staging s
            WHERE NOT EXISTS (
                SELECT 1 FROM crypto_prices p
                WHERE p.id = s.id AND p.last_updated = s.last_updated
            )
        """))

        conn.execute(text("DROP TABLE crypto_prices_staging"))

    print(f"Appended {result.rowcount} new rows to crypto_prices.")


if __name__ == "__main__":
    try:
        load_data_to_postgres()
    except Exception as e:
        print(f"Error loading data: {e}")
        sys.exit(1)
