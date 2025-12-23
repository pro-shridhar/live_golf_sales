# dags/order_sales_dag.py
from datetime import datetime, timedelta
from airflow.decorators import dag, task
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from include.integrations.fever_client import FeverClient
from include.transformations.preprocess import flatten_records
from include.utils.db_utils import get_last_run, upsert_last_run, bulk_insert_df
import os
from dateutil.parser import parse
import pytz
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
        fallback_dt = datetime.now(pytz.UTC) - timedelta(minutes=15)
        fallback_str = fallback_dt.strftime("%Y-%m-%d %H:%M:%S%z")

        last = get_last_run(JOB_NAME, fallback=fallback_str)

        if not last or last.strip() == "":
            return fallback_str

        return last

    @task(execution_timeout=timedelta(minutes=60))
    def fetch_from_api(last_timestamp: str):
        import json
        
        last_timestamp_dt = parse(last_timestamp)
        # FIX: make it timezone-aware
        if last_timestamp_dt.tzinfo is None:
            last_timestamp_dt = last_timestamp_dt.replace(tzinfo=pytz.UTC)
        start_date_dt = last_timestamp_dt + timedelta(minutes=1)
        end_date_dt = datetime.now(pytz.UTC) - timedelta(minutes=1)

        # Fix if start_date is greater than end_date
        if start_date_dt > end_date_dt:
            start_date_dt = end_date_dt - timedelta(minutes=1)

        
        start_date = start_date_dt.strftime("%Y-%m-%d %H:%M")
        end_date = end_date_dt.strftime("%Y-%m-%d %H:%M")


        print(f"Start Date (watermark + 1 min or fallback): {start_date}")
        print(f"End Date (current time - 1 min): {end_date}")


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

        return {"file_path": file_path, "end_date": end_date}

    @task(execution_timeout=timedelta(minutes=30))
    def preprocess_and_load(api_payload: dict):
        import json

        file_path = api_payload.get("file_path")
        end_date = api_payload.get("end_date")
        if not file_path or not os.path.exists(file_path):
            upsert_last_run(JOB_NAME, end_date, 0)
            return {"inserted": 0, "end_date": end_date}

        with open(file_path) as f:
            records = json.load(f)

        # proceed with flattening / inserting
        purchases_df, partners_df, plans_df, tickets_df = flatten_records(records)
        print(f"Purchases: {len(purchases_df)}")
        print(f"Partners:  {len(partners_df)}")
        print(f"Plans:     {len(plans_df)}")
        print(f"Tickets:   {len(tickets_df)}")

        def convert_complex_to_json(val):
            if isinstance(val, (dict, list)):
                try:
                    return json.dumps(val)
                except Exception:
                    return str(val)
            return val

        # Convert for purchases_df (and optionally others)
        for df in [purchases_df, partners_df, plans_df, tickets_df]:
            for col in df.columns:
                df[col] = df[col].apply(convert_complex_to_json)

        inserted_total = 0
        if not purchases_df.empty:
            inserted_total += bulk_insert_df(purchases_df, "fever_purchases_history")
        if not partners_df.empty:
            inserted_total += bulk_insert_df(partners_df, "fever_partners_history")
        if not plans_df.empty:
            inserted_total += bulk_insert_df(plans_df, "fever_plans_history")
        if not tickets_df.empty:
            inserted_total += bulk_insert_df(tickets_df, "fever_tickets_history")

        # update watermark
        upsert_last_run(JOB_NAME, end_date, inserted_total)

        # clean up temporary file
        try:
            os.remove(file_path)
        except Exception:
            pass

        return {"inserted": inserted_total, "end_date": end_date}


    # ---- DAG Flow ----
    last = read_watermark()
    payload = fetch_from_api(last)
    result = preprocess_and_load(payload)

    # Trigger Upsert DAG after pipeline finishes
    trigger_upsert = TriggerDagRunOperator(
        task_id="trigger_upsert_dag",
        trigger_dag_id="upsert_from_views_with_db_utils",  # must match your upsert DAG id
        wait_for_completion=False,  # set True if you want to block until upsert finishes
        reset_dag_run=True
    )

    result >> trigger_upsert


order_sales_dag = order_sales_pipeline()