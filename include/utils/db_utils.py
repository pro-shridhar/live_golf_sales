import os
import json
from pydoc import text
import pandas as pd
import sqlalchemy
from typing import List
from google.cloud.sql.connector import Connector
from airflow.models import Variable

# Keep a global connector so Airflow tasks reuse it
_connector = None

# ============================================================================
# LOCAL DEVELOPMENT CONFIGURATION
# ============================================================================
# Configure via Airflow Variables:
#   USE_LOCAL_DB: "1" to use local PostgreSQL, "0" or unset for Cloud SQL
#   LOCAL_DB_HOST (default: localhost)
#   LOCAL_DB_PORT (default: 5432)
#   LOCAL_DB_USER (default: postgres)
#   LOCAL_DB_PASSWORD (default: postgres)
#   LOCAL_DB_NAME (default: postgres)
USE_LOCAL_DB = Variable.get("USE_LOCAL_DB", default_var="0") == "1"
# ============================================================================

# ============================================================================
# TABLE CONFIGURATION - Switch between backup tables (testing) and production
# ============================================================================
# Controlled via Airflow Variable: TABLE_SUFFIX
# For TESTING: Set to "_backup_20250117" in Airflow Variables
# For PRODUCTION: Set to "" (empty string) in Airflow Variables
TABLE_SUFFIX = Variable.get("TABLE_SUFFIX", default_var="")

# History table names with configurable suffix
HISTORY_TABLES = {
    "purchases": f"fever_purchases_history{TABLE_SUFFIX}",
    "tickets": f"fever_tickets_history{TABLE_SUFFIX}",
    "partners": f"fever_partners_history{TABLE_SUFFIX}",
    "plans": f"fever_plans_history{TABLE_SUFFIX}",
}
# ============================================================================

# ============================================================================
# SQL QUERY PRINTING CONFIGURATION
# ============================================================================
# Controlled via Airflow Variable: PRINT_SQL_QUERIES
# Set to "1" to enable printing of all SQL queries executed
# Set to "0" or unset to disable (default)
PRINT_SQL_QUERIES = Variable.get("PRINT_SQL_QUERIES", default_var="0") == "1"
# ============================================================================

def convert_json_safe(x):
    """Ensure the value is a JSON string, converting if necessary"""
    # Check None first (before pd.isna to avoid array boolean error)
    if x is None:
        return None
    # For scalar values, check if NA
    if not isinstance(x, (dict, list, str)) and pd.isna(x):
        return None
    # If already a string, check if it's valid JSON
    if isinstance(x, str):
        try:
            # Validate it's valid JSON
            json.loads(x)
            return x
        except (json.JSONDecodeError, TypeError):
            # Not valid JSON string, might be corrupted
            return None
    # If it's a dict, list, or other Python object, convert to JSON
    if isinstance(x, (dict, list)):
        try:
            return json.dumps(x)
        except (TypeError, ValueError):
            return None
    # For other types, return None
    return None
    
def _setup_sql_printer(engine):
    """
    Sets up SQLAlchemy event listener to print SQL queries before execution.
    This is called automatically when PRINT_SQL_QUERIES is enabled.
    """
    def sql_printer(conn, cursor, statement, parameters, context, executemany):
        """Event listener to print SQL queries before execution"""
        # Format the query with parameters if available
        if parameters:
            # For executemany (multi-insert with method="multi"), parameters is a list
            if executemany and isinstance(parameters, list) and len(parameters) > 0:
                print(f"\n{'='*80}")
                print(f"SQL Query (chunk with {len(parameters)} rows):")
                print(f"{'='*80}")
                print(statement)
                if len(parameters) <= 3:
                    print(f"\nParameters ({len(parameters)} sets):")
                    for i, params in enumerate(parameters, 1):
                        print(f"  Set {i}: {params}")
                else:
                    print(f"\nParameters: {len(parameters)} parameter sets (showing first 3)")
                    for i, params in enumerate(parameters[:3], 1):
                        print(f"  Set {i}: {params}")
                    print(f"  ... and {len(parameters) - 3} more")
                print(f"{'='*80}\n")
            else:
                # Single execution
                print(f"\n{'='*80}")
                print(f"SQL Query:")
                print(f"{'='*80}")
                print(statement)
                if parameters:
                    print(f"\nParameters: {parameters}")
                print(f"{'='*80}\n")
        else:
            print(f"\n{'='*80}")
            print(f"SQL Query:")
            print(f"{'='*80}")
            print(statement)
            print(f"{'='*80}\n")
        return statement, parameters
    
    # Register the event listener
    sqlalchemy.event.listen(engine, "before_cursor_execute", sql_printer, retval=True)


def get_engine():
    """
    Returns a SQLAlchemy engine that connects to either:
    - Local PostgreSQL (when USE_LOCAL_DB Airflow Variable is set to "1")
    - Cloud SQL Postgres using the Cloud SQL Python Connector (production)
    
    Local DB configuration via Airflow Variables:
    - USE_LOCAL_DB: "1" to enable local DB
    - LOCAL_DB_HOST, LOCAL_DB_PORT, LOCAL_DB_USER, LOCAL_DB_PASSWORD, LOCAL_DB_NAME
    """
    if USE_LOCAL_DB:
        # Local PostgreSQL connection - read from Airflow Variables
        db_host = Variable.get("LOCAL_DB_HOST", default_var="localhost")
        db_port = Variable.get("LOCAL_DB_PORT", default_var="5432")
        db_user = Variable.get("LOCAL_DB_USER", default_var="postgres")
        db_pass = Variable.get("LOCAL_DB_PASSWORD", default_var="postgres")
        db_name = Variable.get("LOCAL_DB_NAME", default_var="postgres")
        
        # Use psycopg2 driver for local connections (more standard)
        # Fallback to pg8000 if psycopg2 is not available
        connection_string = f"postgresql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        
        try:
            engine = sqlalchemy.create_engine(connection_string)
        except Exception:
            # Fallback to pg8000 if psycopg2 fails
            connection_string = f"postgresql+pg8000://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
            engine = sqlalchemy.create_engine(connection_string)
        
        # Set up SQL query printing if enabled
        if PRINT_SQL_QUERIES:
            _setup_sql_printer(engine)
        
        return engine
    
    # Cloud SQL connection (production)
    global _connector
    if _connector is None:
        _connector = Connector()

    # Cloud SQL connection details from Airflow Variables
    project_id = Variable.get("CLOUD_SQL_PROJECT_ID", default_var="project_id")
    region = Variable.get("CLOUD_SQL_REGION", default_var="region")
    instance = Variable.get("CLOUD_SQL_INSTANCE", default_var="db_instance")
    db_user = Variable.get("REPORTING_MYSQL_DB_USER", default_var="db_user")
    db_pass = Variable.get("REPORTING_MYSQL_DB_PASSWORD", default_var="db_pass")
    db_name = Variable.get("REPORTING_MYSQL_DB_NAME", default_var="db_name")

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
    
    # Set up SQL query printing if enabled
    if PRINT_SQL_QUERIES:
        _setup_sql_printer(engine)
    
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
    table_name: target table (automatically maps to backup table if TABLE_SUFFIX is set)
    """
    if df is None or df.empty:
        return 0

    # Map table names to backup tables if TABLE_SUFFIX is set
    table_mapping = {
        "fever_purchases_history": HISTORY_TABLES["purchases"],
        "fever_tickets_history": HISTORY_TABLES["tickets"],
        "fever_partners_history": HISTORY_TABLES["partners"],
        "fever_plans_history": HISTORY_TABLES["plans"],
    }

    # Use mapped table name if it exists, otherwise use original
    actual_table_name = table_mapping.get(table_name, table_name)

    # Final safety check: Ensure JSON fields are JSON strings before insertion
    # This is a last resort safeguard in case data wasn't converted earlier
    json_fields = ['purchase_location_sources', 'gallery_urls', 'taxonomies','coupon']
    df = df.copy()  # Work on a copy to avoid modifying the original
    
    for field in json_fields:
        if field in df.columns:
            df[field] = df[field].apply(convert_json_safe)

    engine = get_engine()
    try:
        with engine.begin() as conn:  # ensures commit/rollback
            df.to_sql(actual_table_name, conn, if_exists=if_exists, index=False, method="multi", chunksize=500)
        return len(df)
    except Exception as e:
        print(f"Error inserting into {actual_table_name}: {e}")
        return 0


def get_latest_purchases_by_ids(purchase_ids: List[int]) -> pd.DataFrame:
    """
    Fetch latest purchase records from history table.

    Args:
        purchase_ids: List of purchase IDs to fetch

    Returns:
        DataFrame with columns: id, sync_date, [all other fields]
        Empty DataFrame if no purchase_ids provided
    """
    if not purchase_ids:
        return pd.DataFrame()

    engine = get_engine()

    # Use configured table name (backup or production)
    table_name = HISTORY_TABLES["purchases"]

    sql = f"""
    WITH ranked AS (
        SELECT t.*,
            ROW_NUMBER() OVER (
                PARTITION BY t.id
                ORDER BY t.sync_date DESC
            ) AS rn
        FROM {table_name} t
        WHERE t.id = ANY(:ids)
    )
    SELECT * FROM ranked WHERE rn = 1;
    """

    with engine.connect() as conn:
        df = pd.read_sql(
            sqlalchemy.text(sql),
            conn,
            params={"ids": purchase_ids}
        )

    return df


def get_latest_tickets_by_ids(ticket_ids: List[int]) -> pd.DataFrame:
    """
    Fetch latest ticket records from history table.

    Args:
        ticket_ids: List of ticket IDs to fetch

    Returns:
        DataFrame with columns: ticket_id, sync_date, [all other fields]
        Empty DataFrame if no ticket_ids provided
    """
    if not ticket_ids:
        return pd.DataFrame()

    engine = get_engine()

    # Use configured table name (backup or production)
    table_name = HISTORY_TABLES["tickets"]

    sql = f"""
    WITH ranked AS (
        SELECT t.*,
            ROW_NUMBER() OVER (
                PARTITION BY t.ticket_id
                ORDER BY t.sync_date DESC
            ) AS rn
        FROM {table_name} t
        WHERE t.ticket_id = ANY(:ids)
    )
    SELECT * FROM ranked WHERE rn = 1;
    """

    with engine.connect() as conn:
        df = pd.read_sql(
            sqlalchemy.text(sql),
            conn,
            params={"ids": ticket_ids}
        )

    return df


def get_latest_partners_by_ids(purchase_ids: List[int]) -> pd.DataFrame:
    """
    Fetch latest partner records from history table.

    Args:
        purchase_ids: List of purchase IDs to fetch

    Returns:
        DataFrame with columns: purchase_id, partner_id, partner_name, sync_date
        Empty DataFrame if no purchase_ids provided
    """
    if not purchase_ids:
        return pd.DataFrame()

    engine = get_engine()

    # Use configured table name (backup or production)
    table_name = HISTORY_TABLES["partners"]

    # Latest by sync_date only (for resync diff comparison)
    sql = f"""
    WITH ranked AS (
        SELECT t.*,
            ROW_NUMBER() OVER (
                PARTITION BY t.purchase_id
                ORDER BY t.sync_date DESC
            ) AS rn
        FROM {table_name} t
        WHERE t.purchase_id = ANY(:ids)
    )
    SELECT * FROM ranked WHERE rn = 1;
    """

    with engine.connect() as conn:
        df = pd.read_sql(
            sqlalchemy.text(sql),
            conn,
            params={"ids": purchase_ids}
        )

    return df


def get_latest_plans_by_ids(purchase_ids: List[int]) -> pd.DataFrame:
    """
    Fetch latest plan records from history table.

    Args:
        purchase_ids: List of purchase IDs to fetch

    Returns:
        DataFrame with columns: purchase_id, plan_id, plan_name, launch, taxonomies, gallery_urls, sync_date
        Empty DataFrame if no purchase_ids provided
    """
    if not purchase_ids:
        return pd.DataFrame()

    engine = get_engine()

    # Use configured table name (backup or production)
    table_name = HISTORY_TABLES["plans"]

    # Latest by sync_date only (for resync diff comparison)
    sql = f"""
    WITH ranked AS (
        SELECT t.*,
            ROW_NUMBER() OVER (
                PARTITION BY t.purchase_id
                ORDER BY t.sync_date DESC
            ) AS rn
        FROM {table_name} t
        WHERE t.purchase_id = ANY(:ids)
    )
    SELECT * FROM ranked WHERE rn = 1;
    """

    with engine.connect() as conn:
        df = pd.read_sql(
            sqlalchemy.text(sql),
            conn,
            params={"ids": purchase_ids}
        )

    return df


def _format_log_value(value):
    """
    Format a value for logging, showing only first char, last char, and length.
    This avoids logging sensitive/verbose data while still providing useful debugging info.
    
    Args:
        value: The value to format (can be any type)
    
    Returns:
        Formatted string showing first char, last char, and length
    """
    if value is None:
        return 'None'
    
    # Convert to string
    str_value = str(value)
    length = len(str_value)
    
    # Handle empty string
    if length == 0:
        return "'' (len=0)"
    
    # Handle single character
    if length == 1:
        return f"'{str_value}' (len=1)"
    
    # For multiple characters, show first char, last char, and length
    first_char = str_value[0]
    last_char = str_value[-1]
    return f"'{first_char}...{last_char}' (len={length})"


def compare_and_filter_diffs(
    api_df: pd.DataFrame,
    db_df: pd.DataFrame,
    pk: str,
    timestamp_col: str
) -> pd.DataFrame:
    """
    Compare API records vs DB records, return only new or updated records.
    Compares ALL columns (except sync_date) to detect any changes.

    Args:
        api_df: DataFrame from Fever API (after flatten_records)
        db_df: DataFrame from DB (latest records from history)
        pk: Primary key column name (e.g., 'id' for purchases, 'ticket_id' for tickets)
        timestamp_col: Not used anymore, kept for backward compatibility

    Returns:
        DataFrame containing only records that are:
        - New (not in DB)
        - Updated (ANY field changed, except sync_date)
    """
    import logging

    if api_df.empty:
        return pd.DataFrame()

    if db_df.empty:
        # All API records are new
        logging.info(f"  📊 Diff Analysis: All {len(api_df)} records are NEW (DB is empty)")
        return api_df

    # Get columns to compare (exclude sync_date from comparison)
    api_cols_to_compare = [col for col in api_df.columns if col != 'sync_date']
    db_cols_to_compare = [col for col in db_df.columns if col != 'sync_date']

    # Find common columns between API and DB
    common_cols = [col for col in api_cols_to_compare if col in db_cols_to_compare]

    # Normalize empty strings to NaN for consistent comparison
    # Copy DataFrames to avoid modifying originals
    api_df_normalized = api_df.copy()
    db_df_normalized = db_df.copy()

    for col in common_cols:
        if col in api_df_normalized.columns:
            api_df_normalized[col] = api_df_normalized[col].replace('', pd.NA)
        if col in db_df_normalized.columns:
            db_df_normalized[col] = db_df_normalized[col].replace('', pd.NA)

    # Merge on primary key with suffixes to compare all fields
    merged = api_df_normalized.merge(
        db_df_normalized[common_cols],
        on=pk,
        how='left',
        suffixes=('_api', '_db'),
        indicator=True
    )

    # Identify new records (not in DB)
    new_mask = merged['_merge'] == 'left_only'

    # For existing records, check if ANY field has changed
    changed_mask = pd.Series([False] * len(merged), index=merged.index)

    # Track which columns were compared
    compared_cols = []
    skipped_cols = []

    for col in common_cols:
        if col == pk:
            continue  # Skip primary key

        # After merge with suffixes, columns that appear in both DFs get suffixed
        col_api = f"{col}_api"
        col_db = f"{col}_db"

        # Both suffixed columns must exist for comparison
        if col_api in merged.columns and col_db in merged.columns:
            # Skip JSON serialized columns - they're not meaningful to compare as strings
            if col in ['purchase_location_sources', 'gallery_urls', 'taxonomies']:
                compared_cols.append(col)
                continue

            # For timestamp columns, preserve None for NULL values, format valid datetimes
            if col in ['created_date_utc', 'updated_date_utc', 'last_ticket_cancelled_date_utc',
                       'last_ticket_transferred_date_utc', 'modified_date_utc', 'purchase_date_utc',
                       'redeemed_date_utc', 'cancellation_date_utc', 'cancellation_first_date_utc',
                       'last_transferred_date_utc', 'session_start_date_utc', 'session_end_date_utc',
                       'session_first_purchasable_date_utc']:
                # Preserve None for NULL values, format valid datetimes
                api_vals = merged[col_api].apply(
                    lambda x: pd.to_datetime(x, errors='coerce').strftime('%Y-%m-%d %H:%M:%S.%f') if pd.notna(x) and x != '' else '__NULL__'
                )
                db_vals = merged[col_db].apply(
                    lambda x: pd.to_datetime(x, errors='coerce').strftime('%Y-%m-%d %H:%M:%S.%f') if pd.notna(x) and x != '' else '__NULL__'
                )
            elif col in ['coupon']:
                # For JSON columns: Normalize single quotes to double quotes
                # API returns str(dict) with single quotes: {'name': 'x'}
                # DB stores JSON with double quotes: {"name": "x"}
                api_vals = merged[col_api].fillna('').astype(str)
                db_vals = merged[col_db].fillna('').astype(str)
                
                # Replace single quotes with double quotes for consistent JSON comparison
                api_vals = api_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')
                db_vals = db_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')
                
                # Normalize JSON: convert single quotes to double quotes
                api_vals = api_vals.str.replace("'", '"', regex=False)
                db_vals = db_vals.str.replace("'", '"', regex=False)
            else:
                # Check if column is boolean type (boolean dtype cannot use fillna(''))
                if merged[col_api].dtype == 'boolean' or merged[col_db].dtype == 'boolean':
                    # For boolean columns: convert directly to string (NaN becomes 'nan')
                    api_vals = merged[col_api].astype(str)
                    db_vals = merged[col_db].astype(str)

                    # Clean up pandas NA representations
                    api_vals = api_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')
                    db_vals = db_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')

                    # Normalize to lowercase for consistent boolean comparison
                    api_vals = api_vals.str.lower()
                    db_vals = db_vals.str.lower()
                else:
                    # For ALL other columns: Normalize empty values FIRST, then convert to string
                    # Step 1: Replace NaN/None with empty string to prevent "nan" string conversion
                    # api_vals = merged[col_api].fillna('').astype(str)
                    # db_vals = merged[col_db].fillna('').astype(str)

                    # Convert columns to pandas 'string' dtype for consistent and null-safe string comparison
                    api_vals = merged[col_api].astype("string") 
                    db_vals = merged[col_db].astype("string") 

                    # Step 2: Clean up any remaining "nan", "None", "<NA>" strings that may have slipped through
                    # (can happen with mixed types or object columns)
                    api_vals = api_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')
                    db_vals = db_vals.replace(['nan', 'None', '<NA>', 'NaT', 'null'], '')

                    # Step 3: Case-insensitive comparison for boolean-like strings
                    # DB has mixed case: "True"/"False" (uppercase) and "true"/"false" (lowercase)
                    # Normalize to lowercase for consistent comparison
                    api_vals = api_vals.str.lower()
                    db_vals = db_vals.str.lower()

            col_changed = (api_vals != db_vals)
            changed_mask = changed_mask | col_changed
            compared_cols.append(col)

            # Log if any changes detected in this column
            if col_changed.any():
                num_changed = col_changed.sum()
                logging.info(f"     🔄 Column '{col}' has {num_changed} changed values")
                
                # Debug: Show first 3 examples of what changed (for troubleshooting)
                if num_changed > 0 and num_changed <= 100:  # Only log details for reasonable change counts
                    changed_indices = col_changed[col_changed].index[:3]
                    for idx in changed_indices:
                        # Get normalized values (after conversion)
                        api_val_normalized = api_vals.iloc[idx] if idx < len(api_vals) else 'N/A'
                        db_val_normalized = db_vals.iloc[idx] if idx < len(db_vals) else 'N/A'
                        
                        # Get original values (before conversion) with types
                        api_val_original = merged[col_api].iloc[idx] if idx < len(merged) else None
                        db_val_original = merged[col_db].iloc[idx] if idx < len(merged) else None
                        
                        api_type = type(api_val_original).__name__
                        db_type = type(db_val_original).__name__
                        
                        # Get purchase ID for reference
                        purchase_id = merged[pk].iloc[idx] if idx < len(merged) else 'N/A'
                        
                        # Format values to avoid logging sensitive/verbose data
                        api_norm_formatted = _format_log_value(api_val_normalized)
                        db_norm_formatted = _format_log_value(db_val_normalized)
                        api_orig_formatted = _format_log_value(api_val_original)
                        db_orig_formatted = _format_log_value(db_val_original)
                        
                        logging.info(f"        ID={purchase_id}: API='{api_norm_formatted}' ({api_type}: {api_orig_formatted}) vs DB='{db_norm_formatted}' ({db_type}: {db_orig_formatted})")
        else:
            skipped_cols.append(col)

    if skipped_cols:
        logging.warning(f"     ⚠️ Skipped comparing columns (not found in merge): {skipped_cols}")

    # Combine new and changed records
    diff_mask = new_mask | changed_mask

    # Debug logging
    logging.info(f"  📊 Diff Analysis (Full Column Comparison):")
    logging.info(f"     Columns compared: {len(compared_cols)} out of {len(common_cols)} common columns")
    logging.info(f"     Total API records: {len(merged)}")
    logging.info(f"     New records (not in DB): {new_mask.sum()}")
    logging.info(f"     Changed records (any field): {changed_mask.sum()}")
    logging.info(f"     Total to insert: {diff_mask.sum()}")
    logging.info(f"     Skipped (unchanged): {(~diff_mask).sum()}")

    # Get rows that are new or changed
    result_merged = merged[diff_mask].copy()

    # Drop merge indicator and DB comparison columns
    result_merged = result_merged.drop(columns=['_merge'])
    db_cols_to_drop = [col for col in result_merged.columns if col.endswith('_db')]
    result_merged = result_merged.drop(columns=db_cols_to_drop)

    # Rename API columns back to original names
    rename_map = {col: col.replace('_api', '') for col in result_merged.columns if col.endswith('_api')}
    result_merged = result_merged.rename(columns=rename_map)

    # Convert JSON fields to JSON strings in the final result
    # This ensures they're in the correct format before returning
    json_fields = ['purchase_location_sources']
    for field in json_fields:
        if field in result_merged.columns:
            result_merged[field] = result_merged[field].apply(convert_json_safe)

    # Return only original API columns in the same order
    final_cols = [col for col in api_df.columns if col in result_merged.columns]
    diff_df = result_merged[final_cols].copy()

    return diff_df

def get_row_count(table_name: str) -> int:
    """
    Returns total row count for a given table.
    """
    engine = get_engine()  # your existing engine method

    with engine.connect() as conn:
        result = conn.execute(f"SELECT COUNT(*) FROM {table_name}")
        return result.scalar()