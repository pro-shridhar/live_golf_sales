import logging
import sqlalchemy
from datetime import datetime, timezone, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator

from include.utils.db_utils import get_engine
from include.config.table_configs import tables_config

logger = logging.getLogger(__name__)

# ---------------------------
# SQL Generation Logic
# ---------------------------

def _generate_single_pk_sql(table_name, cols, pk, view_name, from_ts):
    """Generates UPSERT SQL for a single-column Primary Key."""
    update_cols = [c for c in cols if c != pk]
    update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])
    
    return f"""
        INSERT INTO {table_name} ({', '.join(cols)})
        SELECT  DISTINCT ON ({pk})
        {', '.join(cols)}
        FROM {view_name}
        WHERE sync_date >= TIMESTAMP '{from_ts}'
        ORDER BY {pk}, sync_date DESC
        ON CONFLICT ({pk})
        DO UPDATE SET {update_clause};
    """

def _generate_composite_pk_sql(table_name, cols, pk_list, view_name, from_ts):
    """Generates UPSERT SQL for a multi-column (composite) Primary Key."""
    pk_constraint = ", ".join(pk_list)
    # Filter out all columns that are part of the composite key to update only data columns
    update_cols = [c for c in cols if c not in pk_list]
    update_clause = ", ".join([f"{col} = EXCLUDED.{col}" for col in update_cols])
    
    return f"""
         INSERT INTO {table_name} ({', '.join(cols)})
        SELECT DISTINCT ON ({pk_constraint})
        {', '.join(cols)}
        FROM {view_name}
        WHERE sync_date >= TIMESTAMP '{from_ts}'
        ORDER BY {pk_constraint}, sync_date DESC 
        ON CONFLICT ({pk_constraint})
        DO UPDATE SET {update_clause};
    """

def generate_upsert_sql_from_view(table_name, cols, pk, view_name, from_ts):
    """Routes to the correct SQL generator based on the PK type."""
    if isinstance(pk, list):
        logger.info("Detected COMPOSITE PK for table: %s", table_name)
        return _generate_composite_pk_sql(table_name, cols, pk, view_name, from_ts)
    else:
        logger.info("Detected SINGLE PK for table: %s", table_name)
        return _generate_single_pk_sql(table_name, cols, pk, view_name, from_ts)

# ---------------------------
# Helpers & Callables
# ---------------------------

def to_utc_aware(dt):
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def upsert_table(table_name, **context):
    logger.info("--- Starting upsert for %s ---", table_name)

    config = tables_config.get(table_name)
    if not config:
        raise ValueError(f"Table {table_name} not found in configuration.")

    # Get from_ts from dag_run.conf (manual trigger) or default to 24h ago
    dag_run = context.get("dag_run")
    conf = dag_run.conf if dag_run else {}
    from_ts_raw = conf.get("from_ts")

    if not from_ts_raw:
        # Default logic: if no timestamp is provided, look back 1 day
        from_ts = datetime.now(timezone.utc) - timedelta(days=1)
        logger.info("No from_ts provided in conf. Defaulting to 24h ago: %s", from_ts)
    else:
        from_ts = to_utc_aware(datetime.fromisoformat(from_ts_raw))
        logger.info("Using provided from_ts: %s", from_ts)

    # Generate the correct SQL based on PK type
    sql = generate_upsert_sql_from_view(
        table_name=table_name,
        cols=config["cols"],
        pk=config["pk"],
        view_name=config["view"],
        from_ts=from_ts.strftime('%Y-%m-%d %H:%M:%S'),
    )

    engine = get_engine()
    with engine.begin() as conn:
        result = conn.execute(sqlalchemy.text(sql))
        logger.info("Successfully upserted %s rows into %s", result.rowcount, table_name)

# ---------------------------
# DAG Definition
# ---------------------------

default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="upsert_from_views",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    max_active_runs=1,
    tags=["upsert", "production", "views"],
) as dag:

    tasks = {}

    # Iterate through config to create tasks
    for table_name, config in tables_config.items():
        
        # Check for dedicated strategy - skip if found
        if config.get("strategy") == "dedicated":
            logger.info("Skipping %s: Strategy is dedicated", table_name)
            continue

        tasks[table_name] = PythonOperator(
            task_id=f"upsert_{table_name}",
            python_callable=upsert_table,
            op_args=[table_name],
            provide_context=True,
        )

    # Define explicit order for key tables
    # If a table is missing from config, this won't crash due to dict access safety
    if all(k in tasks for k in ["fever_partners", "fever_plans", "fever_tickets", "fever_purchases"]):
        tasks["fever_partners"] >> tasks["fever_plans"] >> tasks["fever_tickets"] >> tasks["fever_purchases"]