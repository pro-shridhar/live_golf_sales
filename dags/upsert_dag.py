from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import sqlalchemy
from livgolf.db_utils import get_engine  # Import your connection function

# ---------------------------
# Table configurations
# ---------------------------
tables_config = {
    "fever_partners": {
        "cols": ["purchase_id","partner_id","partner_name","sync_date"],
        "pk": "purchase_id",
        "view": "vw_fever_partners"
    },
    "fever_plans": {
        "cols": ["purchase_id","plan_id","plan_name","launch","taxonomies","gallery_urls","sync_date"],
        "pk": "purchase_id",
        "view": "vw_fever_plans"
    },
    "fever_tickets": {
        "cols": [
            "purchase_id","ticket_id","status","quantity","validated_quantity","unitary_price","surcharge","discount",
            "is_invite","created_date_utc","modified_date_utc","purchase_date_utc","redeemed_date_utc",
            "cancellation_date_utc","cancellation_first_date_utc","cancellation_type","last_transferred_date_utc",
            "parent_ticket_id","rating_comment","rating_value","booking_questions","owner_id","owner_email",
            "owner_first_name","owner_last_name","owner_marketing_preference","owner_date_of_birth","owner_language",
            "plan_codes","session_id","session_name","session_start_date_utc","session_end_date_utc",
            "session_available_tickets","session_capacity","session_first_purchasable_date_utc",
            "session_is_addon","session_is_wait_list","venue_name","venue_city","venue_country","venue_timezone",
            "sync_date"
        ],
        "pk": "ticket_id",
        "view": "vw_fever_tickets"
    },
    "fever_purchases": {
        "cols": [
            "id","created_date_utc","updated_date_utc","last_ticket_cancelled_date_utc","last_ticket_transferred_date_utc",
            "surcharge","currency","purchase_channel","payment_method","billing_zip_code","purchase_location_sources","coupon",
            "buyer_id","buyer_email","buyer_first_name","buyer_last_name","buyer_date_of_birth","buyer_language","buyer_marketing_preference",
            "utm_campaign","utm_content","utm_medium","utm_source","utm_term","utm_referring_domain",
            # -------- NEW FIELDS from flattened purchase_location_sources --------
            "pl_city_name", "pl_country_code", "pl_region_code", "pl_postal_code","pl_quality",
            "sync_date"
        ],
        "pk": "id",
        "view": "vw_fever_purchases"
    }
}

# ---------------------------
# Function to generate upsert SQL
# ---------------------------
def generate_upsert_sql_from_view(table_name, cols, pk, view_name):
    update_cols = [c for c in cols if c != pk]
    sql = f"""
    INSERT INTO {table_name} ({', '.join(cols)})
    SELECT {', '.join(cols)} FROM {view_name}
    ON CONFLICT ({pk})
    DO UPDATE SET
    {', '.join([f"{col} = EXCLUDED.{col}" for col in update_cols])};
    """
    return sql

# ---------------------------
# Python callable for each table
# ---------------------------
def upsert_table(table_name):
    config = tables_config[table_name]
    sql = generate_upsert_sql_from_view(table_name, config["cols"], config["pk"], config["view"])
    
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text(sql))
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
    for table_name in tables_config:
        tasks[table_name] = PythonOperator(
            task_id=f"upsert_{table_name}",
            python_callable=upsert_table,
            op_args=[table_name]
        )

    # Execution order
    tasks["fever_partners"] >> tasks["fever_plans"] >> tasks["fever_tickets"] >> tasks["fever_purchases"]