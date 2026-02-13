
from datetime import datetime, timedelta, timezone
from airflow.decorators import dag, task
import logging
import re
from airflow.exceptions import AirflowFailException
from include.utils.gcs_utils import (
    ARCHIVE_BUCKET,
    GEONAMES_SOURCE_BUCKET,
    GEONAMES_SOURCE_PREFIX,
    move_blob,
    list_blobs_with_prefix,
)
from include.transformations.geo import preprocess_geo_location
from include.utils import db_utils
from include.integrations.geonames import GeonamesClient
from include.config.table_configs import tables_config
from include.utils.lock_manager import (
    acquire_resource_lock,
    update_resource_lock,
    get_resource_lock_status
)


# ------------------------------------------------------------------
# DAG Definition
# ------------------------------------------------------------------
@dag(
    dag_id="geo_location_resync_dag",
    schedule_interval="30 3 * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["geonames", "resync", "history"],
    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=5),
    },
)
def geo_location_resync_dag():

    # ------------------------------------------------------------------
    # Step 1: Prepare and upload latest GeoNames files
    # ------------------------------------------------------------------
    @task()
    def prepare_and_upload_task() -> dict:
        geonames_client = GeonamesClient()
        target_date_str = geonames_client.prepare_and_upload_geonames_files()

        return {
            "target_date": target_date_str,
            "sync_timestamp": datetime.now(timezone.utc).isoformat(),
        }

    # ------------------------------------------------------------------
    # Step 2: List incremental files from GCS
    # ------------------------------------------------------------------
    @task()
    def list_geonames_incremental_files() -> list:
        updates_files = list_blobs_with_prefix(
            bucket_name=GEONAMES_SOURCE_BUCKET,
            prefix=f"{GEONAMES_SOURCE_PREFIX}/geonames/updates/",
        )

        deletes_files = list_blobs_with_prefix(
            bucket_name=GEONAMES_SOURCE_BUCKET,
            prefix=f"{GEONAMES_SOURCE_PREFIX}/geonames/deletes/",
        )

        logging.info(
            "Available files - updates: %s, deletes: %s",
            updates_files,
            deletes_files,
        )

        updates_filenames = [blob.split("/")[-1] for blob in updates_files]
        deletes_filenames = [blob.split("/")[-1] for blob in deletes_files]

        all_files = updates_filenames + deletes_filenames

        pattern = re.compile(r"^(modifications|deletes)-\d{4}-\d{2}-\d{2}\.txt$")
        filtered_files = [f for f in all_files if pattern.match(f)]

        filtered_files.sort()
        return filtered_files

    # ------------------------------------------------------------------
    # Step 3: Process one file per task (Dynamic Mapping)
    # ------------------------------------------------------------------
    @task()
    def process_geonames_file(sync_metadata: dict, file_name: str):
        """
        Processes a single GeoNames file.
        Runs in parallel for multiple files.
        """

        engine = db_utils.get_engine()
        geonames_client = GeonamesClient()
        sync_timestamp = datetime.fromisoformat(sync_metadata["sync_timestamp"])

        # --------------------------------------------------------------
        # Acquire resource lock (only for duplicate protection)
        # --------------------------------------------------------------
        try:
            acquire_resource_lock(engine, file_name, "geo_location_resync_dag")
        except Exception:
            status = get_resource_lock_status(engine, file_name)

            if status == "LOCKED":
                raise AirflowFailException(
                    f"File {file_name} is currently being processed by another run."
                )

            # If PROCESSED or FAILED, continue (resync scenario)

        try:
            match = re.search(r"(\d{4}-\d{2}-\d{2})", file_name)
            if not match:
                raise ValueError(f"Invalid filename format: {file_name}")

            file_date_str = match.group(1)

            # ----------------------------------------------------------
            # Process Modifications
            # ----------------------------------------------------------
            if "modifications" in file_name:
                total_inserted_rows = 0

                for chunk_df in geonames_client.get_modifications(file_date_str):
                    if chunk_df.empty:
                        continue

                    processed_df = preprocess_geo_location(
                        chunk_df, sync_timestamp
                    )

                    inserted_rows = db_utils.bulk_insert_df(
                        df=processed_df,
                        table_name=tables_config["geonames"]["view"],
                        if_exists="append",
                    )

                    total_inserted_rows += inserted_rows

                logging.info(
                    "%s: inserted %s records",
                    file_name,
                    total_inserted_rows,
                )

            # ----------------------------------------------------------
            # Process Deletes
            # ----------------------------------------------------------
            elif "deletes" in file_name:
                delete_df = geonames_client.get_deletes(file_date_str)

                if delete_df is not None and not delete_df.empty:
                    delete_df["is_deleted"] = True
                    delete_df["sync_date"] = sync_timestamp

                    delete_df = delete_df.reindex(
                        columns=tables_config["geonames"]["cols"],
                        fill_value=None,
                    )

                    processed_df = preprocess_geo_location(
                        delete_df, sync_timestamp, is_deleted=True
                    )

                    inserted_count = db_utils.bulk_insert_df(
                        df=processed_df,
                        table_name=tables_config["geonames"]["view"],
                        if_exists="append",
                    )

                    logging.info(
                        "%s: inserted %s deleted records",
                        file_name,
                        inserted_count,
                    )

            # ----------------------------------------------------------
            # Mark processed
            # ----------------------------------------------------------
            update_resource_lock(engine, file_name, "PROCESSED")

            # ----------------------------------------------------------
            # Archive file
            # ----------------------------------------------------------
            folder = (
                "geonames/updates"
                if "modifications" in file_name
                else "geonames/deletes"
            )

            move_blob(
                source_bucket=GEONAMES_SOURCE_BUCKET,
                source_path=f"{GEONAMES_SOURCE_PREFIX}/{folder}/{file_name}",
                destination_bucket=ARCHIVE_BUCKET,
                destination_path=f"{folder}/{file_name}",
            )

        except Exception:
            logging.exception("Processing failed for %s", file_name)
            update_resource_lock(engine, file_name, "FAILED")
            raise AirflowFailException(f"Processing failed for {file_name}")

    # ------------------------------------------------------------------
    # DAG Flow
    # ------------------------------------------------------------------
    sync_metadata = prepare_and_upload_task()
    files_list = list_geonames_incremental_files()

    process_tasks = process_geonames_file.partial(
        sync_metadata=sync_metadata).expand(
        file_name=files_list,
    )

    sync_metadata >> files_list >> process_tasks


# Instantiate DAG
dag = geo_location_resync_dag()
