from datetime import datetime
from io import StringIO

import pandas as pd
from sqlalchemy import create_engine
from airflow.sdk import dag, task

CSV_PATH = "/opt/airflow/dags/orders.csv"
DB_URL = "postgresql+psycopg2://postgres:pass@host.docker.internal:5433/postgres"


@dag(schedule="@daily", start_date=datetime(2026, 12, 1), catchup=False)
def orders_pipeline():

    @task
    def extract():
        return pd.read_csv(CSV_PATH).to_json()

    @task
    def transform(raw_json):
        df = pd.read_json(StringIO(raw_json))
        df = df.drop_duplicates()
        df = df[df["price"] > 0]
        df = df.dropna(subset=["product"])
        return df.to_json()

    @task
    def load(clean_json):
        df = pd.read_json(StringIO(clean_json))
        engine = create_engine(DB_URL)
        df.to_sql("orders_clean", engine, if_exists="replace", index=False)
        print("loaded", len(df), "rows")

    load(transform(extract()))


orders_pipeline()