# Mini Orders Pipeline

A small data pipeline that reads a messy sales orders CSV, cleans it, loads it into PostgreSQL, and runs automatically every day with Apache Airflow.

## What it does

1. **Extract:** reads `orders.csv`.
2. **Transform:** removes duplicate rows, drops orders with a negative price, and drops orders with no product.
3. **Load:** writes the cleaned data to the `orders_clean` table in Postgres. Each run replaces the table, so running it twice doesn't duplicate data.

Airflow runs these three steps in order, shows the status of each run, and logs errors.

## Project structure

```
mini-pipeline/
├── orders.csv              # sample messy input data
├── pipeline.py             # the pipeline as a plain Python script
├── docker-compose.yaml     # Airflow setup
├── .env                    # Airflow user settings (not committed)
├── dags/
│   ├── orders.csv          # copy of the input for Airflow
│   └── orders_pipeline.py  # the same pipeline as an Airflow DAG
├── logs/
└── plugins/
```

## Tools

- Python 3 with pandas, SQLAlchemy, and psycopg2
- PostgreSQL 16 in Docker
- Apache Airflow in Docker Compose

## Setup

**1. Create and activate a virtual environment**

```bash
py -m venv .venv
.venv\Scripts\activate
pip install pandas sqlalchemy psycopg2-binary
```

**2. Start PostgreSQL**

Port 5433 is used because another Postgres already uses 5432.

```bash
docker run --name pg-mini -e POSTGRES_PASSWORD=pass -p 5433:5432 -d postgres:16
```

**3. Run the plain Python version**

```bash
py pipeline.py
```

This should print `saved 8 rows`.

**4. Start Airflow**

Put a copy of `orders.csv` in the `dags` folder, then:

```bash
curl.exe -LfO 'https://airflow.apache.org/docs/apache-airflow/3.4.1/docker-compose.yaml'
mkdir dags, logs, plugins
docker compose up airflow-init
docker compose up -d
```

Open http://localhost:8080 and log in with `airflow` / `airflow`. Turn on `orders_pipeline`, then click **Trigger**.

## Checking the results

- In Airflow's Graph view, all three tasks should be green.
- Open the `load` task's logs. You should see `loaded 8 rows`.
- In your database tool, query `SELECT * FROM orders_clean;`.

## Data quality rules

| Problem in the data | Rule applied |
|---|---|
| Duplicate order rows | Keep one copy with `drop_duplicates()` |
| Negative price | Drop the row with `price > 0` |
| Missing product | Drop the row with `dropna(subset=["product"])` |

## What I learned

- A pipeline can run successfully and still produce wrong data, so row counts and rules matter.
- When I renamed a column in the CSV, the `transform` task failed with `KeyError: 'price'`. The Airflow logs showed the exact cause.
- Running the same pipeline twice gives the same result, which makes it safe to rerun.

## Notes

- The database password `pass` and the Airflow login are for local practice only. Don't use them anywhere else.
- Don't commit `.env` or the `.venv` folder to GitHub.

## Next steps

- Replace the sample CSV with a larger real dataset.
- Add dbt for the transformation layer.
- Add data quality tests that stop the pipeline when a check fails.
