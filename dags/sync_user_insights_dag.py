import csv
from io import TextIOWrapper
from datetime import datetime, timezone, timedelta
import sqlalchemy
from google.cloud import storage
from airflow import DAG
from airflow.exceptions import AirflowFailException
from airflow.operators.python import PythonOperator
from include.utils.db_utils import get_engine, bulk_insert_df
from airflow.exceptions import AirflowSkipException
from include.utils.lock_manager import resource_lock, block_if_previous_resource_failed
import logging
from airflow.decorators import dag, task
from upsert_dag import upsert_table
import pandas as pd
from include.utils.gcs_utils import get_gcs_client, SOURCE_BUCKET, ARCHIVE_BUCKET, pick_oldest_blob, move_blob

BATCH_SIZE = 1000
TABLE = "user_insights_metrics_history"

engine = get_engine()

def check_previous_state():
    block_if_previous_resource_failed(engine)

def pick_oldest_file(source_bucket, source_prefix):
    blob_name = pick_oldest_blob(
        bucket_name=source_bucket,
        prefix=source_prefix,
    )

    if not blob_name:
        raise AirflowFailException(
            f"No files found in gs://{source_bucket}/{source_prefix}"
        )

    return {"source_file": blob_name}

@resource_lock(engine, key_arg="filename")
def load_history_task(filename, **context):
    logging.info(f"Loading file into history table: {filename}")

    # CALL THE ACTUAL INGESTION LOGIC
    load_csv_to_history(
        engine = engine,
        bucket_name=SOURCE_BUCKET,
        object_path=filename,
        table_name=TABLE
    )
    logging.info(f"Successfully finished processing {filename}")

def load_csv_to_history(engine, bucket_name, object_path, table_name):
    client = get_gcs_client()
    blob = client.bucket(bucket_name).blob(object_path)

    rows = []
    sync_date = datetime.utcnow()

    with blob.open("rb") as f:
        reader = csv.DictReader(TextIOWrapper(f, encoding="utf-8"))

        for row in reader:
            row["filename"] = object_path.split("/")[-1]
            row["sync_date"] = sync_date
            rows.append(row)

            if len(rows) >= BATCH_SIZE:
                df = pd.DataFrame(rows)
                df.columns = [c.lower() for c in df.columns]
                bulk_insert_df(df, table_name)
                rows.clear()

        # final flush
        if rows:
            df = pd.DataFrame(rows)
            df.columns = [c.lower() for c in df.columns]
            bulk_insert_df(df, table_name)

def upsert_user_insights_callable(**context):
    from_ts = context["params"]["from_ts"]
    upsert_table("user_insights_metrics", from_ts=from_ts)

def move_file_to_archive(**context):
    ti = context["ti"]

    file_path = ti.xcom_pull(
        task_ids="pick_oldest_file",
        key="return_value"
    )["source_file"]

    filename = file_path.split("/")[-1]
    archive_path = f"succeeded/{filename}"

    client = get_gcs_client()

    move_blob(
        source_bucket=SOURCE_BUCKET,
        source_path=file_path,
        destination_bucket=ARCHIVE_BUCKET,
        destination_path=archive_path,
    )

    logging.info(f"Archived file {filename}")

with DAG(
    dag_id="sync_user_insights",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False,
    max_active_runs=1,
    tags=["gcs", "file-ingestion"],
) as dag:

    check_state = PythonOperator(
        task_id="check_previous_state",
        python_callable=check_previous_state,
    )

    pick_file = PythonOperator(
        task_id="pick_oldest_file",
        python_callable=pick_oldest_file,
        op_kwargs={
            "source_bucket": SOURCE_BUCKET,
            "source_prefix": "feverup/user-insights/",
        },
    )

    load_history = PythonOperator(
        task_id="load_history",
        python_callable=load_history_task,
        op_kwargs={
            "filename": "{{ ti.xcom_pull(task_ids='pick_oldest_file')['source_file'] }}"
        },
    )

    upsert_task = PythonOperator(
        task_id="upsert_user_insights",
        python_callable=upsert_user_insights_callable,
        params={
        "from_ts": "{{ dag_run.start_date.isoformat() }}"
        },
    )

    archive = PythonOperator(
        task_id="move_file_to_archive",
        python_callable=move_file_to_archive,
        provide_context=True,
    )

    check_state >> pick_file >> load_history >> upsert_task >> archive
