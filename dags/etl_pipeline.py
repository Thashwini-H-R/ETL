"""A simple Airflow DAG scaffold for the ecommerce ETL.

This DAG is minimal and uses PythonOperator-style callables that import the
local `etl` package functions. It is intentionally trivial so it runs in a
development Airflow without extra dependencies.
"""
from datetime import datetime, timedelta
import os

from typing import TYPE_CHECKING

try:
    if TYPE_CHECKING:
        # Allow type checkers / linters to see Airflow symbols without failing at runtime.
        from airflow import DAG  # type: ignore
        from airflow.operators.python import PythonOperator  # type: ignore
        from airflow.models import Variable  # type: ignore
    else:
        from airflow import DAG
        from airflow.operators.python import PythonOperator
        from airflow.models import Variable
except Exception:
    # Airflow not available (e.g., in local dev or linter); provide minimal stubs
    from types import SimpleNamespace

    class DAG:
        def __init__(self, *args, **kwargs):
            pass
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc, tb):
            return False

    class PythonOperator:
        def __init__(self, *args, **kwargs):
            pass

    class Variable:
        @staticmethod
        def get(key):
            # raise to preserve original fallback behavior in _load
            raise KeyError(key)

from etl.ingest import read_csv_from_path
from etl.transform import transform_csv
from etl.load import save_to_csv, load_processed_from_env


DEFAULT_ARGS = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def _ingest(**context):
    # simple local ingest: expects a sample file in data/staging
    # prefer Olist/Brazilian dataset file names but fall back to generic orders.csv
    olist = 'data/staging/olist_orders_dataset.csv'
    default = 'data/staging/orders.csv'
    src = olist if os.path.exists(olist) else default
    rows = read_csv_from_path(src)
    # push rows count for logging
    context['ti'].xcom_push(key='rows', value=len(rows))


def _transform(**context):
    # prefer Olist orders dataset file if present
    olist = 'data/staging/olist_orders_dataset.csv'
    default = 'data/staging/orders.csv'
    src = olist if os.path.exists(olist) else default
    transform_csv(src, 'data/processed/orders_processed.csv')


def _load(**context):
    # Load processed CSV to Postgres. Prefer Airflow Variable 'DATABASE_URL',
    # fall back to environment variable DATABASE_URL when testing locally.
    processed = 'data/processed/orders_processed.csv'
    conn = None
    try:
        conn = Variable.get('DATABASE_URL')
    except Exception:
        conn = os.environ.get('DATABASE_URL')

    if conn:
        # use helper that expects a conn string
        from etl.load import load_processed_to
        load_processed_to('orders', conn, processed)
    else:
        # no DB configured; write a small placeholder to indicate run
        save_to_csv([], 'data/processed/_placeholder.txt')


with DAG(
    dag_id='ecommerce_etl_pipeline',
    default_args=DEFAULT_ARGS,
    schedule_interval='@daily',
    start_date=datetime(2023, 1, 1),
    catchup=False,
) as dag:
    task_ingest = PythonOperator(task_id='ingest', python_callable=_ingest)
    task_transform = PythonOperator(task_id='transform', python_callable=_transform)
    task_load = PythonOperator(task_id='load', python_callable=_load)

    task_ingest >> task_transform >> task_load
