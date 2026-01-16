import logging
from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sqlalchemy
from include.utils.db_utils import get_engine
from include.config.table_configs import tables_config
# ---------------------------
# Function to generate upsert SQL
# ---------------------------
def generate_upsert_sql_from_view(table_name, cols, pk, view_name, from_sync_date=None):
    update_cols = [c for c in cols if c != pk]

    where_clause = ""
    if from_sync_date is not None:
        where_clause = "WHERE sync_date >= :from_sync_date"

    sql = f"""
    INSERT INTO {table_name} ({', '.join(cols)})
    SELECT {', '.join(cols)} FROM {view_name} {where_clause}  
    ON CONFLICT ({pk})
    DO UPDATE SET
    {', '.join([f"{col} = EXCLUDED.{col}" for col in update_cols])};
    """
    return sql

# ---------------------------
# Python callable for each table
# ---------------------------
def upsert_table(table_name, from_sync_date=None):
    config = tables_config[table_name]
    sql = generate_upsert_sql_from_view(table_name,config["cols"],config["pk"],config["view"], from_sync_date=from_sync_date)
    
    params = {}
    if from_sync_date is not None:
        params["from_sync_date"] = from_sync_date

    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text(sql), params)
    print(f"âœ… Upsert completed for {table_name}")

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
            op_args=[table_name]
        )

    # Execution order
    tasks["fever_partners"] >> tasks["fever_plans"] >> tasks["fever_tickets"] >> tasks["fever_purchases"]