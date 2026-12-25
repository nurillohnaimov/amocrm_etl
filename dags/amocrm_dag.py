import sys
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

# Docker ichida asosiy papkadagi etl.py ni ko'ra olishi uchun yo'l qo'shamiz
sys.path.insert(0, "/opt/airflow")

from etl import run_etl

default_args = {
    "owner": "nurulloh",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="amocrm_daily_etl",
    default_args=default_args,
    description="Har kuni amoCRM dan ma'lumot olib PostgreSQL ga yuklaydigan ETL",
    schedule="0 4 * * *",  # Har kuni UTC 04:00 (Toshkent vaqti bilan 09:00)
    start_date=datetime(2026, 12, 25),
    catchup=False,
    tags=["amocrm", "etl", "daily"],
) as dag:

    run_etl_task = PythonOperator(
        task_id="run_amocrm_etl",
        python_callable=run_etl,
    )

