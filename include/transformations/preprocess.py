# dags/helpers/preprocess.py
import pandas as pd
import json
import ast
import re
from datetime import datetime, timezone
from typing import List, Dict, Tuple, Optional

def parse_json_safe(x):
    if x is None:
        return None
    if isinstance(x, (dict, list)):
        return x
    if pd.isna(x) or x == '':
        return None
    s = str(x)
    try:
        return json.loads(s)
    except Exception:
        try:
            return ast.literal_eval(s)
        except Exception:
            try:
                s2 = s.replace("'", '"').replace("None", "null").replace("True", "true").replace("False", "false")
                return json.loads(s2)
            except Exception:
                return None

def flatten_records(
    records: List[Dict],
    sync_date: Optional[datetime] = None
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Flatten nested API records into normalized DataFrames.

    Args:
        records: List of purchase records from Fever API
        sync_date: Timestamp when this batch was processed. If None, uses current UTC time.

    Returns:
        Tuple of (purchases_df, partners_df, plans_df, tickets_df)
    """
    if sync_date is None:
        sync_date = datetime.now(timezone.utc)

    if not records:
        # return empty DataFrames with expected columns
        purchases_cols = [
            "id","created_date_utc","updated_date_utc","last_ticket_cancelled_date_utc","last_ticket_transferred_date_utc",
            "surcharge","currency","purchase_channel","payment_method","billing_zip_code","purchase_location_sources","coupon",
            "buyer_id","buyer_email","buyer_first_name","buyer_last_name","buyer_date_of_birth","buyer_language","buyer_marketing_preference",
            "utm_campaign","utm_content","utm_medium","utm_source","utm_term","utm_referring_domain"
        ]
        partners_cols = ["purchase_id","partner_id","partner_name"]
        plans_cols = ["purchase_id","plan_id","plan_name","launch","taxonomies","gallery_urls"]
        tickets_cols = [
            "purchase_id","ticket_id","status","quantity","validated_quantity","unitary_price","surcharge","discount",
            "is_invite","created_date_utc","modified_date_utc","purchase_date_utc","redeemed_date_utc",
            "cancellation_date_utc","cancellation_first_date_utc","cancellation_type","last_transferred_date_utc",
            "parent_ticket_id","rating_comment","rating_value","booking_questions","owner_id","owner_email",
            "owner_first_name","owner_last_name","owner_marketing_preference","owner_date_of_birth","owner_language",
            "plan_codes","session_id","session_name","session_start_date_utc","session_end_date_utc",
            "session_available_tickets","session_capacity","session_first_purchasable_date_utc",
            "session_is_addon","session_is_wait_list","venue_name","venue_city","venue_country","venue_timezone"
        ]
        return (pd.DataFrame(columns=purchases_cols),
                pd.DataFrame(columns=partners_cols),
                pd.DataFrame(columns=plans_cols),
                pd.DataFrame(columns=tickets_cols))

    df = pd.DataFrame(records)

    # --- PARTNER ---
    partners = []
    for _, row in df.iterrows():
        partner_data = parse_json_safe(row.get("partner"))
        if partner_data:
            partners.append({
                "purchase_id": row.get("id"),
                "partner_id": partner_data.get("id"),
                "partner_name": partner_data.get("name"),
            })
    partners_df = pd.DataFrame(partners)
    if partners_df.empty:
        partners_df = pd.DataFrame(columns=["purchase_id","partner_id","partner_name"])

    # --- PLAN ---
    plans = []
    for _, row in df.iterrows():
        plan_data = parse_json_safe(row.get("plan"))
        if plan_data:
            entry = {
                "purchase_id": row.get("id"),
                "plan_id": plan_data.get("id"),
                "plan_name": plan_data.get("name"),
                "launch": plan_data.get("launch"),
            }
            # taxonomies
            if plan_data.get("taxonomies"):
                try:
                    entry["taxonomies"] = " | ".join([f"{t.get('id','')}: {t.get('name','')}" for t in plan_data.get("taxonomies",[])])
                except Exception:
                    entry["taxonomies"] = ""
            else:
                entry["taxonomies"] = ""
            # gallery urls
            if plan_data.get("gallery"):
                try:
                    entry["gallery_urls"] = " | ".join([g.get("url","") for g in plan_data.get("gallery",[]) if g.get("url")])
                except Exception:
                    entry["gallery_urls"] = ""
            else:
                entry["gallery_urls"] = ""
            plans.append(entry)
    plans_df = pd.DataFrame(plans)
    if not plans_df.empty:
        plans_df = pd.DataFrame({
            "purchase_id": plans_df["purchase_id"].astype("Int64"),
            "plan_id": plans_df["plan_id"].astype("Int64"),
            "plan_name": plans_df["plan_name"].apply(
                lambda x: str(x) if pd.notna(x) and x != '' else None
            ),
            "launch": pd.to_datetime(plans_df.get("launch").replace(['', None], pd.NA), errors='coerce'),
            "taxonomies": plans_df.get("taxonomies").apply(
                lambda x: str(x) if pd.notna(x) and x != '' else None
            ),
            "gallery_urls": plans_df.get("gallery_urls").apply(
                lambda x: str(x) if pd.notna(x) and x != '' else None
            ),
        })
    else:
        plans_df = pd.DataFrame(columns=["purchase_id","plan_id","plan_name","launch","taxonomies","gallery_urls"])

    # --- TICKETS ---
    tickets = []
    for _, row in df.iterrows():
        ticket_list = parse_json_safe(row.get("tickets"))
        if ticket_list and isinstance(ticket_list, list):
            for t in ticket_list:
                booking_questions = ""
                if t.get("booking_questions"):
                    qs = []
                    for bq in t.get("booking_questions", []):
                        q = bq.get("question","")
                        answers = " | ".join(bq.get("answers", [])) if bq.get("answers") else ""
                        qs.append(f"{q}: {answers}")
                    booking_questions = " || ".join(qs)

                owner_info = t.get("owner") or {}
                session_data = t.get("session") or {}
                venue_data = session_data.get("venue") or {}
                plan_codes_info = ""
                if t.get("plan_codes"):
                    codes = []
                    for pc in t.get("plan_codes",[]):
                        codes.append(f"ID: {pc.get('id')}, Barcode: {pc.get('cd_barcode')}, Used: {pc.get('is_used')}, Validated: {pc.get('is_validated')}")
                    plan_codes_info = " || ".join(codes)

                tickets.append({
                    "purchase_id": row.get("id"),
                    "ticket_id": t.get("id"),
                    "status": t.get("status"),
                    "quantity": t.get("quantity"),
                    "validated_quantity": t.get("validated_quantity"),
                    "unitary_price": t.get("unitary_price"),
                    "surcharge": t.get("surcharge"),
                    "discount": t.get("discount"),
                    "is_invite": t.get("is_invite"),
                    "created_date_utc": t.get("created_date_utc"),
                    "modified_date_utc": t.get("modified_date_utc"),
                    "purchase_date_utc": t.get("purchase_date_utc"),
                    "redeemed_date_utc": t.get("redeemed_date_utc"),
                    "cancellation_date_utc": t.get("cancellation_date_utc"),
                    "cancellation_first_date_utc": t.get("cancellation_first_date_utc"),
                    "cancellation_type": t.get("cancellation_type"),
                    "last_transferred_date_utc": t.get("last_transferred_date_utc"),
                    "parent_ticket_id": t.get("parent_ticket_id"),
                    "rating_comment": t.get("rating_comment"),
                    "rating_value": t.get("rating_value"),
                    "booking_questions": booking_questions,
                    "owner_id": owner_info.get("id"),
                    "owner_email": owner_info.get("email"),
                    "owner_first_name": owner_info.get("first_name"),
                    "owner_last_name": owner_info.get("last_name"),
                    "owner_marketing_preference": owner_info.get("marketing_preference"),
                    "owner_date_of_birth": owner_info.get("date_of_birthday"),
                    "owner_language": owner_info.get("language"),
                    "plan_codes": plan_codes_info,
                    "session_id": session_data.get("id"),
                    "session_name": session_data.get("name"),
                    "session_start_date_utc": session_data.get("start_date_utc"),
                    "session_end_date_utc": session_data.get("end_date_utc"),
                    "session_available_tickets": session_data.get("available_tickets"),
                    "session_capacity": session_data.get("capacity"),
                    "session_first_purchasable_date_utc": session_data.get("first_purchasable_date_utc"),
                    "session_is_addon": session_data.get("is_addon"),
                    "session_is_wait_list": session_data.get("is_wait_list"),
                    "venue_name": venue_data.get("name"),
                    "venue_city": venue_data.get("city"),
                    "venue_country": venue_data.get("country"),
                    "venue_timezone": venue_data.get("timezone"),
                })
    tickets_df = pd.DataFrame(tickets)
    tickets_cols = [
        "purchase_id","ticket_id","status","quantity","validated_quantity","unitary_price","surcharge","discount",
        "is_invite","created_date_utc","modified_date_utc","purchase_date_utc","redeemed_date_utc",
        "cancellation_date_utc","cancellation_first_date_utc","cancellation_type","last_transferred_date_utc",
        "parent_ticket_id","rating_comment","rating_value","booking_questions","owner_id","owner_email",
        "owner_first_name","owner_last_name","owner_marketing_preference","owner_date_of_birth","owner_language",
        "plan_codes","session_id","session_name","session_start_date_utc","session_end_date_utc",
        "session_available_tickets","session_capacity","session_first_purchasable_date_utc",
        "session_is_addon","session_is_wait_list","venue_name","venue_city","venue_country","venue_timezone"
    ]
    if tickets_df.empty:
        tickets_df = pd.DataFrame(columns=tickets_cols)
    else:
        # safe conversion
        for col in tickets_cols:
            if col not in tickets_df.columns:
                tickets_df[col] = pd.NA

        tickets_df = tickets_df.astype({
            "purchase_id":"Int64","ticket_id":"Int64","quantity":"Int64","validated_quantity":"Int64",
            "is_invite":"boolean","owner_marketing_preference":"boolean",
            "session_id":"Int64","session_is_addon":"boolean","session_is_wait_list":"boolean"
        })

        # Convert owner_id: int → bigint → string (without .0), keep None as None
        # Step 1: Convert to nullable Int64 (bigint)
        tickets_df["owner_id"] = pd.to_numeric(tickets_df["owner_id"], errors='coerce').astype("Int64")

        # Step 2: Convert Int64 to string, preserving None (pd.NA becomes None, not "nan")
        tickets_df["owner_id"] = tickets_df["owner_id"].apply(
            lambda x: str(x) if pd.notna(x) else None
        )

        # Convert parent_ticket_id: int → bigint → string (without .0), keep None as None
        tickets_df["parent_ticket_id"] = pd.to_numeric(tickets_df["parent_ticket_id"], errors='coerce').astype("Int64")
        tickets_df["parent_ticket_id"] = tickets_df["parent_ticket_id"].apply(
            lambda x: str(x) if pd.notna(x) else None
        )

        # Convert rating_value to numeric, keep None as None (not "None" string)
        tickets_df["rating_value"] = pd.to_numeric(tickets_df["rating_value"], errors='coerce')
        
        # numeric columns - force float64 to match DB schema (double precision)
        for col in ["unitary_price","surcharge","discount","session_available_tickets","session_capacity"]:
            tickets_df[col] = pd.to_numeric(tickets_df[col], errors='coerce').astype('float64')
        # datetime columns - convert empty strings to None first, then pd.to_datetime handles NULL correctly
        for col in [
            "created_date_utc","modified_date_utc","purchase_date_utc","redeemed_date_utc",
            "cancellation_date_utc","cancellation_first_date_utc","last_transferred_date_utc",
            "session_start_date_utc","session_end_date_utc"
        ]:
            # Replace empty strings with None, then convert to datetime (errors='coerce' handles None → NaT)
            tickets_df[col] = tickets_df[col].replace(['', None], pd.NA)
            tickets_df[col] = pd.to_datetime(tickets_df[col], errors='coerce')
        # date-only columns - format as date strings (YYYY-MM-DD) for text columns in PostgreSQL
        for col in ["owner_date_of_birth","session_first_purchasable_date_utc"]:
            tickets_df[col] = tickets_df[col].replace(['', None], pd.NA)
            tickets_df[col] = pd.to_datetime(tickets_df[col], errors='coerce')
            # Format as date-only string (YYYY-MM-DD) to avoid timestamp conversion
            tickets_df[col] = tickets_df[col].dt.strftime('%Y-%m-%d')
            # Replace 'NaT' strings (from NaT datetime) with None
            tickets_df[col] = tickets_df[col].replace('NaT', None)
        # all remaining columns to string - preserve None as None, not "None" string
        str_cols = set(tickets_cols) - set(tickets_df.select_dtypes(include=['Int64','boolean','float','datetime']).columns)
        for col in str_cols:
            tickets_df[col] = tickets_df[col].apply(
                lambda x: str(x) if pd.notna(x) and x != '' else None
            )

    # --- BUYER + UTM ---
    buyers, utms = [], []
    for _, row in df.iterrows():
        buyer_data = parse_json_safe(row.get("buyer"))
        buyers.append({
            "buyer_id": buyer_data.get("id") if buyer_data else None,
            "buyer_email": buyer_data.get("email") if buyer_data else None,
            "buyer_first_name": buyer_data.get("first_name") if buyer_data else None,
            "buyer_last_name": buyer_data.get("last_name") if buyer_data else None,
            "buyer_date_of_birth": buyer_data.get("date_of_birthday") if buyer_data else None,
            "buyer_language": buyer_data.get("language") if buyer_data else None,
            "buyer_marketing_preference": buyer_data.get("marketing_preference") if buyer_data else None,
        })
        utm_data = parse_json_safe(row.get("utm"))
        utms.append({
            "utm_campaign": utm_data.get("campaign") if utm_data else None,
            "utm_content": utm_data.get("content") if utm_data else None,
            "utm_medium": utm_data.get("medium") if utm_data else None,
            "utm_source": utm_data.get("source") if utm_data else None,
            "utm_term": utm_data.get("term") if utm_data else None,
            "utm_referring_domain": utm_data.get("referring_domain") if utm_data else None,
        })

    buyer_df = pd.DataFrame(buyers)
    utm_df = pd.DataFrame(utms)
    purchases_with_all = pd.concat([
        df.reset_index(drop=True),
        buyer_df.reset_index(drop=True),
        utm_df.reset_index(drop=True)
    ], axis=1)

    # --- PURCHASES ---
    purchases_df = pd.DataFrame()
    expected_cols = [
        "id","created_date_utc","modified_date_utc","last_ticket_cancelled_date_utc",
        "last_ticket_transferred_date_utc","surcharge","currency","purchase_channel","payment_method",
        "billing_zip_code","purchase_location_sources","coupon",
        "buyer_id","buyer_email","buyer_first_name","buyer_last_name","buyer_date_of_birth","buyer_language","buyer_marketing_preference",
        "utm_campaign","utm_content","utm_medium","utm_source","utm_term","utm_referring_domain"
    ]
    for col in expected_cols:
        if col not in purchases_with_all.columns:
            purchases_with_all[col] = pd.NA

     # Keep original list column untouched but create a temporary column for explosion
    purchases_with_all["_tmp_location"] = purchases_with_all["purchase_location_sources"]

    # Explode _tmp_location for all rows (even empty lists)
    purchases_exploded = purchases_with_all.explode("_tmp_location", ignore_index=True)

    # Flatten the exploded item
    def extract_location_fields(x):
        if isinstance(x, dict):
            return {
                "pl_geoname_id": x.get("id_geo_name"),
                "pl_city_name": x.get("city_name"),
                "pl_country_code": x.get("country_code"),
                "pl_region_code": x.get("region_code"),
                "pl_postal_code": x.get("postal_code"),
                "pl_quality": x.get("quality"),
            }
        return {
            "pl_geoname_id":None,
            "pl_city_name": None,
            "pl_country_code": None,
            "pl_region_code": None,
            "pl_postal_code": None,
            "pl_quality": None,
        }

    pls_df = purchases_exploded["_tmp_location"].apply(extract_location_fields).apply(pd.Series)

    # Mapping with type safety - preserve None as None, not "None" string
    purchases_df["id"] = purchases_with_all["id"].astype("Int64")
    purchases_df["surcharge"] = pd.to_numeric(purchases_with_all["surcharge"], errors='coerce')

    # String columns - preserve None as None
    for col in ["currency", "purchase_channel", "payment_method", "billing_zip_code", "buyer_email",
                "buyer_first_name", "buyer_last_name", "buyer_language", "buyer_marketing_preference",
                "utm_campaign", "utm_content", "utm_medium", "utm_source", "utm_term", "utm_referring_domain"]:
        purchases_df[col] = purchases_with_all[col].apply(
            lambda x: str(x) if pd.notna(x) and x != '' else None
        )

    purchases_df["purchase_location_sources"] = purchases_with_all["purchase_location_sources"].apply(lambda x: json.dumps(x))
    purchases_df["coupon"] = purchases_with_all["coupon"].apply(
        lambda x: str(x) if pd.notna(x) and x != '' else None
    )
    purchases_df["buyer_id"] = purchases_with_all["buyer_id"].astype("Int64")

    purchases_df = pd.concat([purchases_exploded.drop(columns=["_tmp_location"]), pls_df], axis=1)

    if not purchases_df.empty:
       purchases_df["pl_geoname_id"] = pd.to_numeric(purchases_df["pl_geoname_id"], errors='coerce').astype("Int64")

    purchases_df = purchases_df.drop(columns=[
        "buyer", "tickets", "plan", "partner", "modified_date_utc","parent_order_id","utm"
    ], errors="ignore")
    
    # CRITICAL: Deduplicate exploded locations - keep HIGHEST quality location per purchase
    # After explosion, multiple location sources create duplicate rows for same purchase_id
    # We must deduplicate BEFORE comparison to avoid false positives
    if not purchases_df.empty and 'pl_quality' in purchases_df.columns:
        # Create quality ranking
        quality_rank = {'HIGH': 3, 'MEDIUM': 2, 'LOW': 1, None: 0}
        purchases_df['_quality_rank'] = purchases_df['pl_quality'].map(quality_rank).fillna(0)
        
        # Sort by ID and quality rank (highest first), then keep first occurrence
        purchases_df = purchases_df.sort_values(
            by=['id', '_quality_rank'], 
            ascending=[True, False]
        ).drop_duplicates(subset=['id'], keep='first').drop(columns=['_quality_rank'])
        
        # Reset index after deduplication
        purchases_df = purchases_df.reset_index(drop=True)
    # Datetime columns - replace empty strings with NA, then convert (errors='coerce' handles NULL → NaT)
    for col in ["created_date_utc", "updated_date_utc", "last_ticket_cancelled_date_utc", "last_ticket_transferred_date_utc"]:
        purchases_df[col] = purchases_df[col].replace(['', None], pd.NA)
        purchases_df[col] = pd.to_datetime(purchases_df[col], errors='coerce', utc=True)
    # Date-only column - keep as datetime64 dtype, pandas will convert to date type in PostgreSQL
    # Explicitly ensure dtype is datetime64[ns] even when all values are NaT
    purchases_df["buyer_date_of_birth"] = purchases_df["buyer_date_of_birth"].replace(['', None], pd.NA)
    purchases_df["buyer_date_of_birth"] = pd.to_datetime(purchases_df["buyer_date_of_birth"], errors='coerce')
    # Force dtype to datetime64[ns] to prevent pandas from converting to object when all values are NaT
    purchases_df["buyer_date_of_birth"] = purchases_df["buyer_date_of_birth"].astype('datetime64[ns]')

    # Add sync_date to all DataFrames for ETL tracking
    purchases_df["sync_date"] = sync_date
    partners_df["sync_date"] = sync_date
    plans_df["sync_date"] = sync_date
    tickets_df["sync_date"] = sync_date

    return purchases_df, partners_df, plans_df, tickets_df

def flatten_plans(records: list[dict]) -> pd.DataFrame:
    """
    Flatten raw 'plans' API data from Fever into a tabular DataFrame.
    Handles nested lists like 'gallery' and 'taxonomies' safely.
    Uses JSON serialization for list fields to avoid CSV issues.
    """

    if not records:
        return pd.DataFrame()

    flat_rows = []
    for rec in records:
        base = {
            "plan_id": rec.get("id"),
            "plan_name": rec.get("name"),
            "partner_id": rec.get("partner_id"),
            "partner_name": rec.get("partner_name"),
            "currency": rec.get("currency"),
            "city": rec.get("city"),
            "state": rec.get("state"),
            "venue": rec.get("venue"),
            "slug": rec.get("slug"),
            "external_provider": rec.get("external_provider"),
            "sessions": rec.get("sessions"),
        }

        # --- Handle gallery safely ---
        gallery_urls = []
        gallery = rec.get("gallery")
        if isinstance(gallery, list):
            for g in gallery:
                if isinstance(g, dict):
                    url = g.get("url")
                    if url:
                        gallery_urls.append(url)

        base["gallery_urls"] = gallery_urls
        base["gallery_count"] = len(gallery_urls)

        # --- Handle taxonomies safely ---
        taxonomy_names = []
        taxonomy_ids = []
        taxonomies = rec.get("taxonomies")
        if isinstance(taxonomies, list):
            for t in taxonomies:
                if isinstance(t, dict):
                    if t.get("name"):
                        taxonomy_names.append(t["name"])
                    if t.get("id"):
                        taxonomy_ids.append(t["id"])

        base["taxonomy_names"] = taxonomy_names
        base["taxonomy_ids"] = taxonomy_ids
        base["taxonomy_count"] = len(taxonomy_names)

        flat_rows.append(base)

    df = pd.DataFrame(flat_rows)

    # --- Safe JSON serialization for lists ---
    for col in ["gallery_urls", "taxonomy_names", "taxonomy_ids"]:
        df[col] = df[col].apply(
            lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, list) else None
        )

    # Ensure uniqueness
    df.drop_duplicates(subset=["plan_id"], inplace=True)

    return df

def flatten_sessions(records):
    """
    Flatten Fever session data.
    """
    if not records:
        return pd.DataFrame()

    session_rows = []
    for rec in records:
        session = rec  # in your example, each record *is* a session

        venue = session.get("venue") or {}
        session_rows.append({
            "session_id": session.get("id"),
            "session_name": session.get("name"),
            "available_tickets": session.get("available_tickets"),
            "capacity": session.get("capacity"),
            "end_date_utc": session.get("end_date_utc"),
            "first_purchasable_date_utc": session.get("first_purchasable_date_utc"),
            "is_addon": session.get("is_addon"),
            "is_wait_list": session.get("is_wait_list"),
            "start_date_utc": session.get("start_date_utc"),
            "venue_city": venue.get("city"),
            "venue_country": venue.get("country"),
            "venue_name": venue.get("name"),
            "venue_timezone": venue.get("timezone"),
        })

    df = pd.DataFrame(session_rows)
    if not df.empty:
        df.drop_duplicates(subset=["session_id"], inplace=True)
        # Convert datetime columns after DataFrame creation
        for col in ["end_date_utc", "first_purchasable_date_utc", "start_date_utc"]:
            df[col] = df[col].replace(['', None], pd.NA)
            df[col] = pd.to_datetime(df[col], errors='coerce')
    return df


def calculate_session_days_python(session_name, start_date_utc=None, end_date_utc=None):
    """
    Python implementation of get_session_days() SQL function.
    Extracts session duration from session_name using regex patterns.
    Falls back to date calculation if no pattern matched.

    Returns:
        Integer (session days) if pattern matched or calculated, 1 as final fallback.

    Patterns matched:
        - "3-Day Pass" or "3 Day Pass" → 3
        - "3-días" or "3 días" → 3
        - "Monday" or "Friday (13 Feb)" → 1
        - "Lunes" or "Martes" → 1
    """
    # Try pattern matching on session_name if available
    if session_name and not pd.isna(session_name):
        session_name_str = str(session_name)

        # Try English "N-Day" or "N Day" pattern (with hyphen or space)
        match = re.search(r'(\d+)[-\s]+[Dd]ay', session_name_str)
        if match:
            return int(match.group(1))

        # Try Spanish "N-días" or "N días" pattern (with hyphen or space)
        match = re.search(r'(\d+)[-\s]+días', session_name_str)
        if match:
            return int(match.group(1))

        # Single day sessions - English weekdays (even with date suffix like "Friday (13 Feb)")
        if re.search(r'\b(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)\b', session_name_str, re.IGNORECASE):
            return 1

        # Spanish weekdays
        if re.search(r'\b(Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo)\b', session_name_str, re.IGNORECASE):
            return 1

    # Fallback: Calculate from dates if both are provided
    if start_date_utc and end_date_utc:
        try:
            start = pd.to_datetime(start_date_utc)
            end = pd.to_datetime(end_date_utc)

            if pd.notna(start) and pd.notna(end):
                # Calculate difference in days (minimum 1)
                diff = (end - start).days
                return max(1, diff)
        except Exception:
            pass

    # Final fallback: default to 1 day
    return 1


def flatten_sessions_with_days(records):
    """
    Flatten Fever session data with session_days calculation.

    Calculates session_days during data ingestion using calculate_session_days_python().
    """
    if not records:
        return pd.DataFrame()

    session_rows = []
    for rec in records:
        session = rec

        venue = session.get("venue") or {}
        session_name = session.get("name")
        start_date_utc = session.get("start_date_utc")
        end_date_utc = session.get("end_date_utc")

        # Calculate session_days using Python function
        session_days = calculate_session_days_python(session_name, start_date_utc, end_date_utc)

        session_rows.append({
            "session_id": session.get("id"),
            "session_name": session_name,
            "available_tickets": session.get("available_tickets"),
            "capacity": session.get("capacity"),
            "end_date_utc": pd.to_datetime(end_date_utc, errors="coerce"),
            "first_purchasable_date_utc": pd.to_datetime(session.get("first_purchasable_date_utc"), errors="coerce"),
            "is_addon": session.get("is_addon"),
            "is_wait_list": session.get("is_wait_list"),
            "start_date_utc": pd.to_datetime(start_date_utc, errors="coerce"),
            "venue_city": venue.get("city"),
            "venue_country": venue.get("country"),
            "venue_name": venue.get("name"),
            "venue_timezone": venue.get("timezone"),
            "session_days": session_days,
        })

    df = pd.DataFrame(session_rows)
    if not df.empty:
        df.drop_duplicates(subset=["session_id"], inplace=True)
    return df
