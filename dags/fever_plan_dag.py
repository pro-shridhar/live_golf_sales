from datetime import datetime, timedelta, timezone
from airflow.decorators import dag, task
from include.integrations.fever_client import FeverClient
from include.transformations.preprocess import flatten_plans
from include.utils import db_utils
import pandas as pd
import logging
from include.utils.dag_utils import get_schedule_interval


@dag(
    dag_id="fever_plan_dag",
    schedule_interval=get_schedule_interval("@hourly"),  # ⏰ runs every hour
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["fever", "plans"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
)
def fever_plan_dag():
    @task()
    def fetch_plans():
        """Fetch all plans data from Fever API."""
        client = FeverClient()
        records, error = client.get_plans()
        if error:
            raise ValueError(f"Failed to fetch plans: {error}")
        logging.info(f"✅ Fetched {len(records)} plans from Fever API.")
        return records

    @task()
    def preprocess_plans(records):
        """Flatten and clean the plans JSON."""
        df = flatten_plans(records)
        if df.empty:
            logging.warning("⚠️ No plan records to process.")
        return df.to_dict(orient="records")

    @task()
    def load_full_refresh(records_dict):
        """Replace 'plans' table with latest data every hour."""
        if not records_dict:
            logging.warning("⚠️ No plan data to load — skipping refresh.")
            return 0

        df = pd.DataFrame(records_dict)

        # 🔁 Full refresh: replace entire table
        inserted = db_utils.bulk_insert_df(df, "master_plans", if_exists="replace")

        # ✅ Track ETL run in config table
        current_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S%z")
        # db_utils.upsert_last_run("fever_plan_dag", current_ts, batch_count=inserted)

        logging.info(f"🚀 Full refresh complete — {inserted} rows loaded at {current_ts}.")
        return inserted

    # --- DAG Flow ---
    records = fetch_plans()
    processed = preprocess_plans(records)
    load_full_refresh(processed)


dag = fever_plan_dag()
