# Cryptocurrency ETL Pipeline

An automated, end-to-end data pipeline that collects daily market data for the top cryptocurrencies, keeps a growing price history in PostgreSQL, and visualizes it in Metabase. The whole stack runs in Docker containers and is orchestrated by Apache Airflow.

## 🛠 Tech Stack
* **Orchestration:** Apache Airflow
* **Database:** PostgreSQL
* **Data Processing:** Python (Pandas, SQLAlchemy)
* **Visualization:** Metabase
* **Infrastructure:** Docker & Docker Compose

## ⚙️ Pipeline Architecture

```
CoinGecko API ──► Extract ──► Load ──► Transform ──► Metabase
                  (CSV)     crypto_prices   crypto_analytics
                            (history)       (enriched)
```

The Airflow DAG runs daily, with automatic retries, in three stages:

1. **Extract:** Fetches market data for Bitcoin, Ethereum, Ripple, Solana and Cardano from the CoinGecko API. The task fails loudly on API errors so Airflow can retry it.
2. **Load:** Lands each batch in a staging table, then **appends** only new rows to `crypto_prices`. Re-running a day does not create duplicates, so the table builds up a clean price history over time.
3. **Transform:** Enriches the full history with Pandas: prices in Saudi Riyals (SAR), market cap in billions, and a price-level category. The result is written to `crypto_analytics` for the dashboards.

PostgreSQL and Metabase use Docker volumes, so the history and dashboards survive container restarts.

## 🚀 How to Run the Project

1. **Clone the repository**
   ```bash
   git clone https://github.com/ariffalshehri/crypto_data_pipeline.git
   cd crypto_data_pipeline
   ```

2. **Set your credentials**
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and set your own passwords and keys. The `.env` file is ignored by Git, so your secrets never get committed.

3. **Start the services**
   ```bash
   docker-compose up -d
   ```

4. **Open the web interfaces**
   * **Airflow:** http://localhost:8080 (sign in with `AIRFLOW_ADMIN_USER` / `AIRFLOW_ADMIN_PASSWORD` from your `.env`)
   * **Metabase:** http://localhost:3000 (connect it to the PostgreSQL database using the credentials from your `.env`)

## 📊 Screenshots
<img width="1403" height="595" alt="Project screenshot 1" src="https://github.com/user-attachments/assets/2fda3ced-baec-41e3-a813-cc16f753e088" />
<img width="1416" height="853" alt="Project screenshot 2" src="https://github.com/user-attachments/assets/6b7fb2bc-d2b0-4640-8b74-d08a7f114a5d" />
