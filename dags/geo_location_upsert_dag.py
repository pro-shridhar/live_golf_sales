from datetime import datetime, timedelta, timezone
from airflow.decorators import dag, task
import logging
from include.utils import db_utils
from include.config.table_configs import tables_config  
from include.utils.upsert_utils import upsert_table
import sqlalchemy

@dag(
    dag_id="geo_location_upsert_dag",
    schedule_interval=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["geographic", "geonames", "main"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
    params={
        "from_sync_date": None  
    }
)
def geo_location_upsert_dag():
    """
    Build geonames main table from geonames_history using a dedup view.
    """

    @task()
    def get_sync_date(params) -> datetime:
        if params.get("from_sync_date"):
            sync_date = datetime.fromisoformat(params["from_sync_date"])
        else:
            sync_date = datetime.now(timezone.utc) - timedelta(days=1)

        logging.info(f"Using from_sync_date: {sync_date}")
        return sync_date

    @task()
    def upsert_geonames(sync_date: datetime):
        upsert_table("geonames", from_sync_date=sync_date)        

    sync_date = get_sync_date()
    upsert_geonames(sync_date)

dag = geo_location_upsert_dag()