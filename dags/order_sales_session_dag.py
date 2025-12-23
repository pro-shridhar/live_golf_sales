from datetime import datetime, timedelta
from airflow.decorators import dag, task
import sqlalchemy
from include.integrations.fever_client import FeverClient
from include.utils.db_utils import bulk_insert_df, get_engine
from include.transformations.preprocess import flatten_sessions_with_days
from include.utils.dag_utils import get_schedule_interval

@dag(
    dag_id="order_sales_session_dag",
    schedule_interval=get_schedule_interval("@hourly"),  # runs every hour
    start_date=datetime(2024, 1, 1),
    catchup=False,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=5)},
    tags=["fever", "order_sales", "session"],
)
def order_sales_session():
    """
    Fetch order-sales data from Fever API, flatten session details,
    and fully refresh the session table in Postgres every hour.
    """

    @task()
    def fetch_data():
        """Fetch all session data from Fever API."""
        client = FeverClient()
        records, error = client.get_sessions()
        if error:
            raise ValueError(f"Failed to fetch session: {error}")
        print(f"Fetched {len(records)} session from Fever API.")
        return records

    @task
    def process_and_load(records):
        if not records:
            print("No records found")
            return 0

        df = flatten_sessions_with_days(records)
        if df.empty:
            print("No session data found after flattening")
            return 0

        print(f"Flattened {len(df)} session records")
        print(f"session_days populated: {df['session_days'].notna().sum()} / {len(df)}")

        # Load to temp table
        bulk_insert_df(df, "order_sales_session_temp", if_exists="replace")

        # UPSERT: preserves manual session_days fixes
        engine = get_engine()
        with engine.begin() as conn:
            conn.execute(sqlalchemy.text("""
                INSERT INTO fever_sessions
                SELECT * FROM order_sales_session_temp
                ON CONFLICT (session_id)
                DO UPDATE SET
                    session_name = EXCLUDED.session_name,
                    available_tickets = EXCLUDED.available_tickets,
                    capacity = EXCLUDED.capacity,
                    end_date_utc = EXCLUDED.end_date_utc,
                    first_purchasable_date_utc = EXCLUDED.first_purchasable_date_utc,
                    is_addon = EXCLUDED.is_addon,
                    is_wait_list = EXCLUDED.is_wait_list,
                    start_date_utc = EXCLUDED.start_date_utc,
                    venue_city = EXCLUDED.venue_city,
                    venue_country = EXCLUDED.venue_country,
                    venue_name = EXCLUDED.venue_name,
                    venue_timezone = EXCLUDED.venue_timezone,
                    session_days = CASE
                        WHEN fever_sessions.session_days IS NULL
                             OR fever_sessions.session_days = 0
                        THEN EXCLUDED.session_days
                        ELSE fever_sessions.session_days
                    END;
            """))
        print(f"Loaded {len(df)} session records.")
        return len(df)

    records = fetch_data()
    process_and_load(records)


order_sales_session_dag = order_sales_session()
