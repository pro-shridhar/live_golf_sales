from datetime import datetime, timedelta
from airflow.decorators import dag, task
from livgolf.fever_client import FeverClient
from livgolf.db_utils import bulk_insert_df,get_engine
from livgolf.preprocess import flatten_sessions

@dag(
    dag_id="order_sales_session_dag",
    schedule_interval="@hourly",  # runs every hour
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
        print(f"✅ Fetched {len(records)} session from Fever API.")
        return records

    @task
    def process_and_load(records):
        if not records:
            print("No records found")
            return 0

        # Flatten and load full-refresh to Postgres
        df = flatten_sessions(records)
        if df.empty:
            print("No session data found after flattening")
            return 0

        # full refresh load
        bulk_insert_df(df, "order_sales_session_temp", if_exists="replace")

        # rename temp to final (atomic swap)
        # from livgolf.db_utils import get_engine
        engine = get_engine()
        with engine.begin() as conn:
            conn.execute("""
                TRUNCATE TABLE fever_sessions;

                INSERT INTO fever_sessions
                SELECT * FROM order_sales_session_temp;
            """)
        print(f"Loaded {len(df)} session records (full refresh).")
        return len(df)

    records = fetch_data()
    process_and_load(records)


order_sales_session_dag = order_sales_session()
