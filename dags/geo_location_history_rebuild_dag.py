from datetime import datetime, timedelta, timezone
from airflow.decorators import dag, task
import logging
import os
import re
import requests
import zipfile
import pandas as pd
from include.transformations.geo import preprocess_admin_codes, preprocess_geo_location
from include.utils import db_utils
from include.utils.upsert_utils import upsert_table

@dag(
    dag_id="geo_location_history_rebuild_dag",
    schedule_interval=None,
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    max_active_tasks=3, # Maximum number of active tasks; adjustable as needed
    tags=["geographic", "country_data", "one_off"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
     params={
        "from_ts": None,
        "batch_days": None
    }
)
def geo_location_history_rebuild_dag():
    """DAG to ingest GeoNames country-level geographic data into the database."""

    TEMP_DIR = "/tmp/geonames_data"
    BASE_URL = "https://download.geonames.org/export/dump/"
    TABLE_NAME = "geonames_history"
    CHUNK_SIZE = 50_000

    COLUMNS = [
        "geoname_id", "name", "asciiname", "alternatenames",
        "latitude", "longitude", "feature_class", "feature_code",
        "country_code", "cc2", "admin1_code", "admin2_code",
        "admin3_code", "admin4_code", "population", "elevation",
        "dem", "timezone", "modification_date",
    ]

    @task()
    def get_country_codes():
        logging.info("Fetching country codes from GeoNames")
        response = requests.get(BASE_URL, timeout=60)
        response.raise_for_status()

        codes = sorted(set(re.findall(r'href="([A-Z]{2})\.zip"', response.text)))
        logging.info(f"Found {len(codes)} country codes")
        return codes

    @task()
    def fetch_and_extract_country_data(country_code: str) -> dict:
        os.makedirs(TEMP_DIR, exist_ok=True)

        # Capture fetch time BEFORE API call
        fetch_time = datetime.now(timezone.utc)

        zip_path = os.path.join(TEMP_DIR, f"{country_code}.zip")
        txt_path = os.path.join(TEMP_DIR, f"{country_code}.txt")

        url = f"{BASE_URL}{country_code}.zip"
        logging.info(f"Downloading and extracting {url}")

        r = requests.get(url, stream=True, timeout=60)
        r.raise_for_status()

        with open(zip_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(TEMP_DIR)

        logging.info(f"Extracted {txt_path}")
        return {
        "txt_path": txt_path,
        "sync_date": fetch_time,
    }

    @task()
    def process_and_load_country(country_file_metadata: dict) -> dict:
        total_inserted = 0
        
        txt_path = country_file_metadata["txt_path"]
        sync_date = country_file_metadata["sync_date"]


        logging.info(f"Loading data from {txt_path}")

        for chunk_df in pd.read_csv(
            txt_path,
            sep="\t",
            names=COLUMNS,
            header=None,
            dtype=str,
            chunksize=CHUNK_SIZE,
            encoding="utf-8",
            on_bad_lines="skip",
        ) :
            logging.info(f"Processing chunk with {len(chunk_df)} rows")
            processed_df = preprocess_geo_location(chunk_df, sync_date)
            inserted = db_utils.bulk_insert_df(
                df=processed_df,
                table_name=TABLE_NAME,
                if_exists="append",
            )

            total_inserted += inserted
            logging.info(f"Inserted {inserted} rows from {os.path.basename(txt_path)}")

        total_rows = db_utils.get_row_count(TABLE_NAME)


        # Clean up temp files (txt + zip)
        try:
            os.remove(txt_path)
            zip_path = txt_path.replace(".txt", ".zip")
            if os.path.exists(zip_path):
                os.remove(zip_path)
        except Exception as e:
            logging.warning(f"Failed to delete temp files for {txt_path}: {e}")

        return {
            "file": os.path.basename(txt_path),
            "inserted": total_inserted,
            "total_rows": total_rows,
        }
        
    @task()
    def get_final_total_rows(load_results: list[dict]):
        final_total = max(result['total_rows'] for result in load_results)
        logging.info(f"Final total rows in table: {final_total}")
        return final_total
    
    @task()
    def fetch_admin_data(filename: str) -> dict:
        os.makedirs(TEMP_DIR, exist_ok=True)
        url = f"{BASE_URL}{filename}"
        txt_path = os.path.join(TEMP_DIR, filename)
        

        logging.info(f"Downloading {url}")
        r = requests.get(url, timeout=60)
        r.raise_for_status()

        with open(txt_path, "wb") as f:
            f.write(r.content)
        
        # Capture fetch time here as sync_date
        fetch_time = datetime.now(timezone.utc)

        return {
        "txt_path": txt_path,
        "sync_date": fetch_time,
    }
    
    @task()
    def process_and_load_admin(file_metadata: dict, columns: list, table_name: str, file_name: str) -> dict:
        total_inserted = 0
        txt_path = file_metadata["txt_path"]
        sync_date = file_metadata.get("sync_date")

        logging.info(f"Loading admin data from {txt_path}")

        for chunk_df in pd.read_csv(
            txt_path,
            sep="\t",
            names=columns,
            header=None,
            dtype=str,
            chunksize=CHUNK_SIZE,
            encoding="utf-8",
            on_bad_lines="skip",
        ):
            processed_df = preprocess_admin_codes(chunk_df, sync_date)
            inserted = db_utils.bulk_insert_df(
                df=processed_df,
                table_name=table_name,
                if_exists="append",
            )
            total_inserted += inserted
            logging.info(f"Inserted {inserted} rows from {file_name}")

        total_rows = db_utils.get_row_count(table_name)

        try:
            os.remove(txt_path)
        except Exception as e:
            logging.warning(f"Failed to delete temp file {txt_path}: {e}")

        return {
            "file": file_name,
            "inserted": total_inserted,
            "total_rows": total_rows,
        }
    @task()
    def upsert_geonames(**kwargs):
        upsert_table("geonames", **kwargs)
    

    @task()
    def upsert_admin(**kwargs):

        tables = ["geonames_admin_code1", "geonames_admin_code2"]

        for table in tables:
            upsert_table(table, **kwargs)
    
    # ---------------- DAG wiring ----------------
    country_codes = get_country_codes()
    country_file_metadata = fetch_and_extract_country_data.expand(country_code=country_codes)
    load_results = process_and_load_country.expand(country_file_metadata=country_file_metadata)
    final_total = get_final_total_rows(load_results)

    # -------- Admin1 --------
    admin1_metadata = fetch_admin_data.override(
        task_id="admin1_codes"
    )("admin1CodesASCII.txt")

    admin1_load_result = process_and_load_admin.override(
        task_id="process_admin1_codes"
    )(
        admin1_metadata,
        ["code", "name", "asciiname", "geonameid"],
        "geonames_admin_code1_history",
        "admin1CodesASCII.txt",
    )

    # -------- Admin2 --------
    admin2_metadata = fetch_admin_data.override(
        task_id="admin2_codes"
    )("admin2Codes.txt")

    admin2_load_result = process_and_load_admin.override(
        task_id="process_admin2_codes"
    )(
        admin2_metadata,
        ["code", "name", "asciiname", "geonameid"],
        "geonames_admin_code2_history",
        "admin2Codes.txt",
    )

    (
        country_codes
        >> country_file_metadata
        >> load_results
        >> final_total
        >> admin1_metadata
        >> admin1_load_result
        >> admin2_metadata
        >> admin2_load_result
        >> upsert_geonames()
        >> upsert_admin()
    )

dag = geo_location_history_rebuild_dag()

