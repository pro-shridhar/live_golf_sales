import logging
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timezone
import logging
import sqlalchemy

from include.utils.db_utils import get_engine
from include.config.table_configs import tables_config


logger = logging.getLogger(__name__)


# Helper: convert datetime to UTC-aware
def to_utc_aware(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


# Generate incremental upsert SQL
def generate_upsert_sql_from_view(table_name, cols, pk, view_name, from_ts):
    update_cols = [c for c in cols if c != pk]

    return f"""
        INSERT INTO {table_name} ({', '.join(cols)})
        SELECT {', '.join(cols)}
        FROM {view_name}
        WHERE sync_date >= TIMESTAMP '{from_ts}'
        ON CONFLICT ({pk})
        DO UPDATE SET
        {', '.join([f"{col} = EXCLUDED.{col}" for col in update_cols])};
    """


# ---------------------------
# Python callable for each table
# ---------------------------
def upsert_table(table_name, **context):
    logger.info("Starting upsert for %s", table_name)

    config = tables_config[table_name]
    dag_run = context.get("dag_run")
    conf = dag_run.conf if dag_run else {}

    from_ts = conf.get("from_ts")
    if not from_ts:
        logger.info("Skipping %s — from_ts not provided", table_name)
        return

    from_ts = to_utc_aware(datetime.fromisoformat(from_ts))
    logger.info("Using from_ts: %s", from_ts)

    sql = generate_upsert_sql_from_view(
        table_name,
        config["cols"],
        config["pk"],
        config["view"],
        from_ts,
    )

    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(sqlalchemy.text(sql))
        logger.info("Upserted %s rows into %s", result.rowcount, table_name)


# ---------------------------
# DAG Definition
# ---------------------------
default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "start_date": datetime(2025, 9, 22),
    "retries": 1,
}

with DAG(
    dag_id="upsert_from_views_with_db_utils",
    default_args=default_args,
    schedule_interval=None,
    catchup=False,
    tags=["upsert", "cloud-composer", "views", "db_utils"],
) as dag:

    tasks = {}
    for table_name in tables_config:
    for table_name, config in tables_config.items():

    # Skip tables handled by a dedicated DAG
        if config.get("strategy") == "dedicated":
            logging.info(
                f"Skipping {table_name} in generic upsert DAG"
            )
            continue
        tasks[table_name] = PythonOperator(
            task_id=f"upsert_{table_name}",
            python_callable=upsert_table,
            op_args=[table_name],
            provide_context=True,
        )

    # Execution order (adjust if needed)
    tasks["fever_partners"] \
        >> tasks["fever_plans"] \
        >> tasks["fever_tickets"] \
        >> tasks["fever_purchases"]
