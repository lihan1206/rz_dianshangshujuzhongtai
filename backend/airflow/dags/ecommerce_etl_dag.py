from datetime import datetime

import requests
from airflow import DAG
from airflow.operators.python import PythonOperator

BASE_URL = "http://backend:8000"


def run_collect():
    requests.post(f"{BASE_URL}/api/etl/collect/1", timeout=60)


def run_etl():
    requests.post(f"{BASE_URL}/api/etl/run", json={"mode": "incremental"}, timeout=120)


with DAG(
    dag_id="ecommerce_middle_platform_etl",
    start_date=datetime(2025, 1, 1),
    schedule="0 */2 * * *",
    catchup=False,
    tags=["ecommerce", "etl"],
) as dag:
    collect_task = PythonOperator(task_id="collect_orders", python_callable=run_collect)
    etl_task = PythonOperator(task_id="transform_and_aggregate", python_callable=run_etl)

    collect_task >> etl_task
