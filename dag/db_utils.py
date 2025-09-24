import os
import pandas as pd
import sqlalchemy
from google.cloud.sql.connector import Connector

# Keep a global connector so Airflow tasks reuse it
_connector = None


def get_engine():
    """
    Returns a SQLAlchemy engine that connects securely to Cloud SQL Postgres
    using the Cloud SQL Python Connector with pg8000 driver.
    """
    global _connector
    if _connector is None:
        _connector = Connector()

    # Cloud SQL connection details
    project_id = "project_id"
    region = "region"
    instance = "db_instance"
    db_user = "db_user"
    db_pass = "db_pass"
    db_name = "db_name"

    instance_connection_name = f"{project_id}:{region}:{instance}"

    def getconn():
        return _connector.connect(
            instance_connection_name,
            "pg8000",
            user=db_user,
            password=db_pass,
            db=db_name,
        )

    engine = sqlalchemy.create_engine(
        "postgresql+pg8000://",
        creator=getconn,
    )
    return engine


def ensure_config_table():
    create_sql = """
    CREATE TABLE IF NOT EXISTS etl_config_v3 (
      job_name TEXT PRIMARY KEY,
      last_run_timestamptz TIMESTAMPTZ,
      last_batch_count INTEGER,
      updated_at TIMESTAMPTZ DEFAULT now()
    );
    """
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text(create_sql))


def get_last_run(job_name: str, fallback="2023-02-02 00:00:00+00"):
    ensure_config_table()
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(
            sqlalchemy.text("SELECT last_run_timestamptz FROM etl_config_v3 WHERE job_name = :job"),
            {"job": job_name}
        ).fetchone()
        if result and result[0]:
            return result[0].strftime("%Y-%m-%d %H:%M")  # UTC by default
        else:
            return fallback


def upsert_last_run(job_name: str, ts_iso: str, batch_count: int = 0):
    ensure_config_table()
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text("""
            INSERT INTO etl_config_v3 (job_name, last_run_timestamptz, last_batch_count, updated_at)
            VALUES (:job, :ts, :count, now())
            ON CONFLICT (job_name) DO UPDATE
            SET last_run_timestamptz = EXCLUDED.last_run_timestamptz,
                last_batch_count = EXCLUDED.last_batch_count,
                updated_at = now();
        """), {"job": job_name, "ts": ts_iso, "count": batch_count})


def bulk_insert_df(df, table_name: str, if_exists: str = "append"):
    """
    Bulk insert using pandas to_sql.
    df: pandas DataFrame
    table_name: target table
    """
    if df is None or df.empty:
        return 0

    engine = get_engine()
    # df.to_sql(table_name, engine, if_exists=if_exists, index=False, method="multi", chunksize=500)
    # return len(df)
    try:
        with engine.begin() as conn:  # ensures commit/rollback
            df.to_sql(table_name, conn, if_exists=if_exists, index=False, method="multi", chunksize=500)
        return len(df)
    except Exception as e:
        print(f"Error inserting into {table_name}: {e}")
        return 0