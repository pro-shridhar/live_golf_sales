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
def generate_upsert_sql_from_view(table_name, cols, pk, view_name, from_ts, to_ts):
    """
    Generates UPSERT SQL for single or composite primary keys.

    pk: str | list[str]
    """

    # Normalize pk → list
    if isinstance(pk, str):
        pk_cols = [pk]
    elif isinstance(pk, (list, tuple)) and pk:
        pk_cols = list(pk)
    else:
        raise ValueError("pk must be a non-empty string or list of strings")

    pk_sql = ", ".join(pk_cols)

    # Exclude PK columns from update set
    update_cols = [c for c in cols if c not in pk_cols]
    update_clause = ", ".join(f"{col} = EXCLUDED.{col}" for col in update_cols)

    return f"""
        INSERT INTO {table_name} ({', '.join(cols)})
        SELECT DISTINCT ON ({pk_sql})
            {', '.join(cols)}
        FROM {view_name}
        WHERE sync_date >= TIMESTAMP '{from_ts}'
        AND sync_date <  TIMESTAMP '{to_ts}'
        ORDER BY {pk_sql}, sync_date DESC
        ON CONFLICT ({pk_sql})
        DO UPDATE SET {update_clause};
    """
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

    logger.info("dag_run.conf = %s",dag_run.conf if dag_run else None)
                
    conf = dag_run.conf if dag_run else {}
    from_ts_raw = conf.get("from_ts")

    if not from_ts_raw:
        # Default logic: if no timestamp is provided, look back 1 day
        from_ts = datetime.now(timezone.utc) - timedelta(days=1)
        logger.info("No from_ts provided in conf. Defaulting to 24h ago: %s", from_ts)
    else:
        from_ts = to_utc_aware(datetime.fromisoformat(from_ts_raw))
        logger.info("Using provided from_ts: %s", from_ts)
    
    engine = get_engine()

    # batch_days = 1  # change to 6h/12h if needed
    batch_days = conf.get("batch_days", 1)
    batch_days = int(batch_days) if batch_days else None

    current_ts = from_ts
    end_ts = datetime.now(timezone.utc)  # or pass a to_ts if you have one

    while current_ts.strftime("%Y-%m-%d") < end_ts.strftime("%Y-%m-%d"):
        # next_ts = current_ts + timedelta(days=batch_days)
        next_ts = min(current_ts + timedelta(days=batch_days),end_ts)

        if current_ts >= next_ts:
            break

        logger.info("Running batch from %s to %s", current_ts, next_ts)

        sql = generate_upsert_sql_from_view(
            table_name=table_name,
            cols=config["cols"],
            pk=config["pk"],
            view_name=config["view"],
            from_ts=current_ts.strftime('%Y-%m-%d %H:%M:%S'),
            to_ts=next_ts.strftime('%Y-%m-%d %H:%M:%S'),  # 👈 new param
        )

        with engine.begin() as conn:
            result = conn.execute(sqlalchemy.text(sql))
            logger.info(
                "Batch upserted %s rows into %s",
                result.rowcount,
                table_name
            )

        current_ts = next_ts
