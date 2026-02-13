"""
Order Sales Resync DAG - Intelligent diff-based sync for historical data

This DAG resyncs sales data with intelligent diff comparison to avoid redundant inserts.
Schedule: Hourly
Default: Last 2 hours of data (CREATED_DATE_UTC)
Configurable: Custom date ranges and date field selection (CREATED_DATE_UTC or UPDATED_DATE_UTC)
"""

from datetime import datetime, timedelta, timezone
from airflow.decorators import dag, task
from airflow.operators.trigger_dagrun import TriggerDagRunOperator
from airflow.operators.python import BranchPythonOperator  
from airflow.operators.empty import EmptyOperator        
import logging
from include.integrations.fever_client import FeverClient
from include.transformations.preprocess import flatten_records
from include.utils.db_utils import (
    bulk_insert_df,
    get_latest_purchases_by_ids,
    get_latest_tickets_by_ids,
    get_latest_partners_by_ids,
    get_latest_plans_by_ids,
    compare_and_filter_diffs,
    get_last_run
)
from include.utils.dag_utils import get_schedule_interval
import pandas as pd
import json


# Configuration
DATE_FIELD = "UPDATED_DATE_UTC"  # or "UPDATED_DATE_UTC"


@dag(
    dag_id="order_sales_resync_dag",
    schedule=get_schedule_interval("@hourly"),  # Run every hour
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["fever-api", "resync", "incremental"],
    default_args={
        "owner": "data-engineer",
        "retries": 1,
        "retry_delay": timedelta(minutes=5),
    },
    params={
        "date_from": "",  # Override with custom date (YYYY-MM-DD HH:MM format)
        "date_to": "",    # Override with custom date (YYYY-MM-DD HH:MM format)
        "date_field": DATE_FIELD,  # CREATED_DATE_UTC or UPDATED_DATE_UTC
    }
)
def order_sales_resync():
    """
    Resync DAG with intelligent diff comparison.

    Default behavior: Sync last 2 hours of data
    Manual override: Pass date_from/date_to params for custom range
    """

    @task(execution_timeout=timedelta(minutes=15))
    def fetch_partition_metadata(**context):
        """
        Fetch partition metadata for the specified date range.
        Default: Last 2 hours up to the sales DAG watermark (to avoid overlap)
        """
        params = context.get("params", {})
        date_from_param = params.get("date_from")
        date_to_param = params.get("date_to")
        date_field = params.get("date_field", DATE_FIELD)

        # Get the sales DAG watermark to avoid processing data that sales DAG handles
        sales_dag_watermark = get_last_run("order_sales_fetch")
        logging.info(f"📌 Sales DAG watermark: {sales_dag_watermark}")
        
        # Parse watermark once for reuse
        watermark_dt = datetime.strptime(sales_dag_watermark, "%Y-%m-%d %H:%M")
        watermark_dt = watermark_dt.replace(tzinfo=timezone.utc)

        current_time = datetime.now(timezone.utc)

        # CASE 4 — No dates provided → default incremental window
        if not date_from_param and not date_to_param:
            date_to = min(watermark_dt, current_time - timedelta(minutes=30))
            logging.info(f"watermark_dt: {watermark_dt}, current_time: {current_time}, date_to: {date_to}")
            date_from = date_to - timedelta(hours=2)

        # CASE 2 — Only date_from provided
        elif date_from_param and not date_to_param:
            safe_now = current_time - timedelta(minutes=30)
            date_from = datetime.strptime(date_from_param, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            date_to = min(watermark_dt, safe_now)

            if date_from >= date_to:
                logging.warning(
                    f"Provided date_from ({date_from}) is ahead of safe boundary ({date_to}). "
                    "Resetting to default 2-hour window."
                )
                date_from = date_to - timedelta(hours=2)

        # CASE 3 — Only date_to provided
        elif date_to_param and not date_from_param:
            date_to = datetime.strptime(date_to_param, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            date_to = min(date_to, watermark_dt)
            date_from = date_to - timedelta(hours=2)

        # CASE 1 — Both provided
        else:
            safe_now = current_time - timedelta(minutes=30)

            date_from = datetime.strptime(date_from_param, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            date_to = datetime.strptime(date_to_param, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)

            # Cap date_to to safe boundary
            date_to = min(date_to, watermark_dt, safe_now)

            # 🚨 Guardrail
            if date_from >= date_to:
                logging.warning(
                    f"Invalid custom window: date_from={date_from}, date_to={date_to}. "
                    "Adjusting to safe 2-hour window."
                )
                date_to = min(watermark_dt, safe_now)
                date_from = date_to - timedelta(hours=2)

        date_from_str = date_from.strftime("%Y-%m-%d %H:%M")
        date_to_str = date_to.strftime("%Y-%m-%d %H:%M")

        logging.info(f"📅 Resync range: {date_from_str} to {date_to_str} ({date_field})")

        # Fetch partition metadata
        client = FeverClient()
        partitions, error = client.get_partition_info(date_from_str, date_to_str, date_field)

        if error:
            raise Exception(f"Failed to fetch partition metadata: {error}")

        if not partitions:
            logging.warning("⚠️ No partitions found for date range - no data to resync")
            return []

        logging.info(f"✅ Found {len(partitions)} partitions to process")
        return {
            "partitions": partitions,
            "date_from": date_from_str,
            "date_to": date_to_str,
            "date_field": date_field
        }

    @task(execution_timeout=timedelta(minutes=120))
    def process_partitions_with_diff(metadata: dict):
        """
        Process each partition with intelligent diff comparison.
        Only insert new or updated records.
        """
        partitions = metadata.get("partitions", [])
        if not partitions:
            logging.info("No partitions to process")
            return 0

        client = FeverClient()
        sync_date = datetime.now(timezone.utc)

        logging.info("Fetching authentication token...")
        token = client._get_token()

        total_api_records = 0
        total_purchases_inserted = 0
        total_tickets_inserted = 0
        total_partners_inserted = 0
        total_plans_inserted = 0
        
        # Track failed partitions
        failed_partitions = []

        for idx, partition in enumerate(partitions, start=1):
            endpoint = partition.get("endpoint")
            if not endpoint:
                logging.warning(f"⚠️ Partition {idx} missing endpoint - skipping")
                failed_partitions.append({"partition": idx, "endpoint": None, "error": "Missing endpoint"})
                continue

            logging.info(f"📦 Processing partition {idx}/{len(partitions)}: {endpoint}")

            try:
                # Fetch partition data
                records, error, token = client.fetch_sales_search_partition(endpoint, token=token)

                if error:
                    raise Exception(f"Fetch failed: {error}")

                if not records:
                    logging.info(f"⏭️ Partition {idx} empty - skipping")
                    continue

                total_api_records += len(records)
                logging.info(f"  ↓ Fetched {len(records)} records from API")

                # Flatten records
                purchases_df, partners_df, plans_df, tickets_df = flatten_records(records, sync_date)

                # Debug logging for tickets
                logging.info(f"  📊 Preprocessing results:")
                logging.info(f"     Purchases: {len(purchases_df)} rows")
                logging.info(f"     Partners:  {len(partners_df)} rows")
                logging.info(f"     Plans:     {len(plans_df)} rows")
                logging.info(f"     Tickets:   {len(tickets_df)} rows")

                # === PURCHASES: Diff-based insert ===
                if not purchases_df.empty:
                    purchase_ids = purchases_df["id"].dropna().astype(int).tolist()
                    logging.info(f"  🔍 Comparing {len(purchase_ids)} purchases...")

                    # Fetch latest DB records (by sync_date only, not quality-based)
                    db_purchases_df = get_latest_purchases_by_ids(purchase_ids)

                    logging.info(f"     DB purchases: Fetched {len(db_purchases_df)} records from backup for comparison")
                    # Compare and filter diffs
                    diff_purchases_df = compare_and_filter_diffs(
                        api_df=purchases_df,
                        db_df=db_purchases_df,
                        pk="id",
                        timestamp_col="updated_date_utc"
                    )

                    if not diff_purchases_df.empty:
                        logging.info(f"     Inserting {len(diff_purchases_df)} purchases")
                        inserted = bulk_insert_df(diff_purchases_df, "fever_purchases_history")
                        total_purchases_inserted += inserted
                        logging.info(f"  ✅ Inserted {inserted}/{len(purchases_df)} purchases (skipped {len(purchases_df) - inserted} unchanged)")
                    else:
                        logging.info(f"  ⏭️ All {len(purchases_df)} purchases already up-to-date - skipped")

                # === TICKETS: Diff-based insert ===
                if not tickets_df.empty:
                    ticket_ids = tickets_df["ticket_id"].dropna().astype(int).tolist()
                    logging.info(f"  🔍 Comparing {len(ticket_ids)} tickets...")
                    logging.info(f"     API tickets: {len(tickets_df)} total, {len(ticket_ids)} unique ticket_ids")

                    # Fetch latest DB records (by sync_date only, not modified_date)
                    db_tickets_df = get_latest_tickets_by_ids(ticket_ids)
                    logging.info(f"     DB tickets: Fetched {len(db_tickets_df)} records from backup for comparison")

                    # Compare and filter diffs
                    diff_tickets_df = compare_and_filter_diffs(
                        api_df=tickets_df,
                        db_df=db_tickets_df,
                        pk="ticket_id",
                        timestamp_col="modified_date_utc"
                    )

                    if not diff_tickets_df.empty:
                        logging.info(f"     Inserting {len(diff_tickets_df)} tickets")
                        inserted = bulk_insert_df(diff_tickets_df, "fever_tickets_history")
                        total_tickets_inserted += inserted
                        logging.info(f"  ✅ Inserted {inserted}/{len(tickets_df)} tickets (skipped {len(tickets_df) - inserted} unchanged)")
                    else:
                        logging.info(f"  ⏭️ All {len(tickets_df)} tickets already up-to-date - skipped")
                else:
                    logging.warning(f"  ⚠️ No tickets found in this partition (tickets_df is empty)")

                # === PARTNERS: Diff-based insert ===
                if not partners_df.empty:
                    purchase_ids = partners_df["purchase_id"].dropna().astype(int).tolist()
                    logging.info(f"  🔍 Comparing {len(purchase_ids)} partners...")

                    # Fetch latest DB records (by sync_date only)
                    db_partners_df = get_latest_partners_by_ids(purchase_ids)
                    logging.info(f"     DB partners: Fetched {len(db_partners_df)} records from backup for comparison")

                    # Compare and filter diffs
                    diff_partners_df = compare_and_filter_diffs(
                        api_df=partners_df,
                        db_df=db_partners_df,
                        pk="purchase_id",
                        timestamp_col="created_date_utc"
                    )

                    if not diff_partners_df.empty:
                        logging.info(f"     Inserting {len(diff_partners_df)} partners")
                        inserted = bulk_insert_df(diff_partners_df, "fever_partners_history")
                        total_partners_inserted += inserted
                        logging.info(f"  ✅ Inserted {inserted}/{len(partners_df)} partners (skipped {len(partners_df) - inserted} unchanged)")
                    else:
                        logging.info(f"  ⏭️ All {len(partners_df)} partners already up-to-date - skipped")

                # === PLANS: Diff-based insert ===
                if not plans_df.empty:
                    purchase_ids = plans_df["purchase_id"].dropna().astype(int).tolist()
                    logging.info(f"  🔍 Comparing {len(purchase_ids)} plans...")

                    # Fetch latest DB records (by sync_date only)
                    db_plans_df = get_latest_plans_by_ids(purchase_ids)
                    logging.info(f"     DB plans: Fetched {len(db_plans_df)} records from backup for comparison")

                    # Compare and filter diffs
                    diff_plans_df = compare_and_filter_diffs(
                        api_df=plans_df,
                        db_df=db_plans_df,
                        pk="purchase_id",
                        timestamp_col="launch"
                    )

                    if not diff_plans_df.empty:
                        logging.info(f"     Inserting {len(diff_plans_df)} plans")
                        inserted = bulk_insert_df(diff_plans_df, "fever_plans_history")
                        total_plans_inserted += inserted
                        logging.info(f"  ✅ Inserted {inserted}/{len(plans_df)} plans (skipped {len(plans_df) - inserted} unchanged)")
                    else:
                        logging.info(f"  ⏭️ All {len(plans_df)} plans already up-to-date - skipped")

                logging.info(f"  ✅ Partition {idx} processed successfully")

            except Exception as e:
                error_msg = str(e)
                logging.error(f"❌ Partition {idx} processing failed: {error_msg}")
                failed_partitions.append({
                    "partition": idx,
                    "endpoint": endpoint,
                    "error": error_msg
                })
                continue

        # Summary
        logging.info("=" * 60)
        logging.info("📊 RESYNC SUMMARY")
        logging.info("=" * 60)
        logging.info(f"Total API records fetched:     {total_api_records}")
        logging.info(f"Purchases inserted (diff):     {total_purchases_inserted}")
        logging.info(f"Tickets inserted (diff):       {total_tickets_inserted}")
        logging.info(f"Partners inserted (diff):      {total_partners_inserted}")
        logging.info(f"Plans inserted (diff):         {total_plans_inserted}")
        logging.info(f"Failed partitions:             {len(failed_partitions)}/{len(partitions)}")
        logging.info("=" * 60)

        return {
            "total_api_records": total_api_records,
            "purchases_inserted": total_purchases_inserted,
            "tickets_inserted": total_tickets_inserted,
            "partners_inserted": total_partners_inserted,
            "plans_inserted": total_plans_inserted,
            "failed_partitions": failed_partitions,
            "total_partitions": len(partitions)
        }

    def decide_trigger_upsert(**context):
        ti = context["ti"]
        result = ti.xcom_pull(task_ids="process_partitions_with_diff")

        total_inserted = (
            result.get("purchases_inserted", 0)
            + result.get("tickets_inserted", 0)
            + result.get("partners_inserted", 0)
            + result.get("plans_inserted", 0)
        )

        if total_inserted > 0:
            logging.info(f"{total_inserted} new records inserted. Triggering upsert DAG.")
            return "trigger_upsert"

        logging.info("No new records inserted. Skipping upsert DAG trigger.")
        return "skip_trigger_upsert"

    branch_trigger = BranchPythonOperator(
        task_id="decide_trigger_upsert",
        python_callable=decide_trigger_upsert,
        provide_context=True,
    )

    skip_trigger_upsert = EmptyOperator(task_id="skip_trigger_upsert")

    @task()
    def check_for_failures(result: dict):
        """
        Check for partition failures and raise exception if any occurred.
        This runs AFTER the upsert DAG is triggered (if needed) to ensure data refresh happens.
        """
        failed_partitions = result.get("failed_partitions", [])
        total_partitions = result.get("total_partitions", 0)
        
        if failed_partitions:
            error_details = "\n".join([
                f"  Partition {fp['partition']} ({fp.get('endpoint', 'N/A')}): {fp['error']}"
                for fp in failed_partitions
            ])
            error_message = (
                f"❌ Task failed: {len(failed_partitions)} out of {total_partitions} partitions failed to process.\n"
                f"Failed partitions:\n{error_details}"
            )
            logging.error(error_message)
            raise Exception(error_message)

        logging.info("✅ All partitions processed successfully")
        return result

    # Define flow
    metadata = fetch_partition_metadata()
    result = process_partitions_with_diff(metadata)
    # trigger_result = trigger_upsert(result)

    # # Check for failures AFTER conditionally triggering upsert DAG
    # result >> trigger_result >> check_for_failures(result)

    # Trigger Upsert DAG after pipeline finishes
    trigger_upsert_task = TriggerDagRunOperator(
        task_id="trigger_upsert",
        trigger_dag_id="upsert_from_views_with_db_utils",
        wait_for_completion=False,
        reset_dag_run=True,
        conf={
            "from_ts": "{{ dag_run.start_date.isoformat() }}"
        },
    )

    # Check for failures AFTER triggering upsert DAG
    result >> branch_trigger
    branch_trigger >> trigger_upsert_task
    branch_trigger >> skip_trigger_upsert
    trigger_upsert_task >> check_for_failures(result)
    skip_trigger_upsert >> check_for_failures(result)


# Instantiate DAG
dag_instance = order_sales_resync()