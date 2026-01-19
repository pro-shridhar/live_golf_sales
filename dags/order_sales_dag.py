# dags/order_sales_dag.py
from datetime import datetime, timedelta
import os
import json
import pytz
from dateutil.parser import parse

from airflow.decorators import dag, task
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.operators.python import BranchPythonOperator
from airflow.operators.empty import EmptyOperator

from include.integrations.fever_client import FeverClient
from include.transformations.preprocess import flatten_records
from include.utils.db_utils import (
    get_last_run,
    upsert_last_run,
    bulk_insert_df,
)
from include.utils.dag_utils import get_schedule_interval

JOB_NAME = "order_sales_fetch"

default_args = {
    "owner": "data-engineer",
    "depends_on_past": False,
    "email_on_failure": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

@dag(
    dag_id="order_sales_daily",
    default_args=default_args,
    schedule=get_schedule_interval(timedelta(minutes=15)),
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["fever-api", "etl"],
)
def order_sales_pipeline():
    
    @task()
    def read_watermark():
        # Use a more conservative fallback (15 minutes ago)
        fallback_dt = datetime.now(pytz.UTC) - timedelta(minutes=15)
        fallback_str = fallback_dt.strftime("%Y-%m-%d %H:%M")

        last = get_last_run(JOB_NAME, fallback=fallback_str)

        if not last or last.strip() == "":
            return fallback_str

        return last

    @task(execution_timeout=timedelta(minutes=60))
    def fetch_from_api(last_timestamp: str):
        import json
        
        # Parse the watermark timestamp
        last_timestamp_dt = parse(last_timestamp)
        # Ensure it's timezone-aware (UTC)
        if last_timestamp_dt.tzinfo is None:
            last_timestamp_dt = last_timestamp_dt.replace(tzinfo=pytz.UTC)
        
        # Calculate start date (watermark + 1 minute to avoid duplicates)
        start_date_dt = last_timestamp_dt + timedelta(minutes=1)
        
        # Calculate end date with API-aware buffer
        # Use 30 minutes buffer because API sometimes takes up to 30 minutes to update data
        current_time = datetime.now(pytz.UTC)
        end_date_dt = current_time - timedelta(minutes=30)
        
        # Calculate time difference for logging
        time_diff_minutes = (current_time - last_timestamp_dt).total_seconds() / 60
        
        # Check if we should skip this run (watermark too recent)
        # Skip if start_date >= end_date (no valid time window)
        # This happens when watermark is less than 31 minutes ago (1 min offset + 30 min buffer)
        if start_date_dt >= end_date_dt:
            print(f"SKIPPING: Watermark is too recent. Start date would be >= end date.")
            print(f"Watermark (last run): {last_timestamp}")
            print(f"Would start at: {start_date_dt.strftime('%Y-%m-%d %H:%M')} UTC")
            print(f"Would end at: {end_date_dt.strftime('%Y-%m-%d %H:%M')} UTC")
            print(f"Current Time: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
            print(f"Time since watermark: {time_diff_minutes:.1f} minutes")
            print(f"Skipping to avoid duplicates and 'future data' errors. Will retry on next schedule.")
            # Return skip indicator - don't update watermark, let next run try again
            return {"skip": True, "reason": "watermark_too_recent", "end_date": None}
        
        start_date = start_date_dt.strftime("%Y-%m-%d %H:%M")
        end_date = end_date_dt.strftime("%Y-%m-%d %H:%M")

        print(f"Watermark (last run): {last_timestamp}")
        print(f"Start Date (watermark + 1 min): {start_date} UTC")
        print(f"End Date (current time - 30 min): {end_date} UTC")
        print(f"Current Time: {current_time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
        print(f"Time since watermark: {time_diff_minutes:.1f} minutes")
        print(f"Time window: {(end_date_dt - start_date_dt).total_seconds() / 60:.1f} minutes")

        client = FeverClient()
        # fetch both created and updated records
        # records_created, err_created = client.get_order_sales(last_timestamp, end_date, date_field="CREATED_DATE_UTC")
        records_updated, err_updated = client.get_order_sales(start_date, end_date, date_field="UPDATED_DATE_UTC")

        if err_updated:
            raise Exception(f"API fetch error: updated={err_updated}")

        # lists records
        records = records_updated
        print(f"Number of records fetched: {len(records)}")
        
        # save temp file
        tmp_dir = "/tmp/airflow_api_data"
        os.makedirs(tmp_dir, exist_ok=True)
        file_path = os.path.join(tmp_dir, f"orders_{last_timestamp.replace(' ','_')}.json")
        with open(file_path, "w") as f:
            json.dump(records, f)

        return {"file_path": file_path, "end_date": end_date, "skip": False}

    @task(execution_timeout=timedelta(minutes=30))
    def preprocess_and_load(api_payload: dict):
        import json

        # Check if this run was skipped
        if api_payload.get("skip", False):
            reason = api_payload.get("reason", "unknown")
            print(f"Run was skipped. Reason: {reason}")
            print(f"Watermark not updated - next run will retry with same watermark")
            return {"inserted": 0, "end_date": None, "skipped": True}

        file_path = api_payload.get("file_path")
        end_date = api_payload.get("end_date")
        if not file_path or not os.path.exists(file_path):
            if end_date:
                upsert_last_run(JOB_NAME, end_date, 0)
            return {"inserted": 0, "end_date": end_date, "skipped": False}

        with open(file_path) as f:
            records = json.load(f)

        # proceed with flattening / inserting
        purchases_df, partners_df, plans_df, tickets_df = flatten_records(records)
        print(f"Purchases: {len(purchases_df)}")
        print(f"Partners:  {len(partners_df)}")
        print(f"Plans:     {len(plans_df)}")
        print(f"Tickets:   {len(tickets_df)}")


        inserted_total = 0
        if not purchases_df.empty:
            inserted_total += bulk_insert_df(purchases_df, "fever_purchases_history")
        if not partners_df.empty:
            inserted_total += bulk_insert_df(partners_df, "fever_partners_history")
        if not plans_df.empty:
            inserted_total += bulk_insert_df(plans_df, "fever_plans_history")
        if not tickets_df.empty:
            inserted_total += bulk_insert_df(tickets_df, "fever_tickets_history")

        # update watermark only if we actually processed data
        if end_date:
            upsert_last_run(JOB_NAME, end_date, inserted_total)

        # clean up temporary file
        try:
            os.remove(file_path)
        except Exception:
            pass

        return {"inserted": inserted_total, "end_date": end_date, "skipped": False}

    # --------------------------------------------------
    # Decide whether to trigger upsert DAG
    # --------------------------------------------------
    def decide_upsert(**context):
        ti = context["ti"]
        result = ti.xcom_pull(task_ids="preprocess_and_load")

        if not result:
            return "skip_upsert"

        if result.get("skipped"):
            print("⏭ Skipping upsert: sales DAG skipped")
            return "skip_upsert"

        if result.get("inserted", 0) > 0:
            print("✅ Triggering upsert DAG")
            return "trigger_upsert"

        print("⏭ Skipping upsert: no rows inserted")
        return "skip_upsert"

    branch = BranchPythonOperator(
        task_id="decide_upsert",
        python_callable=decide_upsert,
        provide_context=True,
    )

    # --------------------------------------------------
    # Trigger / Skip tasks
    # --------------------------------------------------
    trigger_upsert = TriggerDagRunOperator(
        task_id="trigger_upsert",
        trigger_dag_id="upsert_from_views_with_db_utils",
        wait_for_completion=False,
        reset_dag_run=True,
        conf={
            "from_ts": "{{ dag_run.start_date.isoformat() }}"
        },
    )

    skip_upsert = EmptyOperator(task_id="skip_upsert")

    # --------------------------------------------------
    # DAG flow
    # -----------------------------------
    last = read_watermark()
    payload = fetch_from_api(last)
    result = preprocess_and_load(payload)

    result >> branch
    branch >> trigger_upsert
    branch >> skip_upsert


order_sales_dag = order_sales_pipeline()