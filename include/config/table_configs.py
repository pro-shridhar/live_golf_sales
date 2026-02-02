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
            "pl_city_name", "pl_country_code", "pl_region_code", "pl_postal_code","pl_quality","pl_geoname_id","sync_date"

            
        ],
        "pk": "id",
        "view": "vw_fever_purchases"
    },
    "geonames": {
        "cols": [
            "geoname_id", "name","asciiname","alternatenames","latitude","longitude","feature_class","feature_code","country_code","cc2","admin1_code","admin2_code",
            "admin3_code","admin4_code","population","elevation","dem","timezone","modification_date","sync_date","is_deleted"
        ],
        "pk": "geoname_id",
        "view": "geonames_history",
        "strategy": "dedicated",
    },
    "geonames_admin_code1": {
        "cols": ["code", "name", "asciiname", "geonameid", "sync_date"],
        "pk": ["geonameid"],
        "view": "geonames_admin_code1_history",
        "strategy": "dedicated",
    },
    "geonames_admin_code2": {
        "cols": ["code", "name", "asciiname", "geonameid", "sync_date"],
        "pk": ["geonameid"],
        "view": "geonames_admin_code2_history",
        "strategy": "dedicated",
    },
    "user_insights_metrics": {
        "cols": [
            "ID_PLAN",
            "DS_PLAN",
            "ID_SESSION",
            "DS_SESSION_LABEL",
            "DT_ORDER_ITEM_PURCHASED_DAY_UTC",
            "DT_ORDER_ITEM_PURCHASED_HOUR_24H_UTC",
            "MALE_PCT",
            "FEMALE_PCT",
            "PARTNER_PCT",
            "FAMILY_PCT",
            "FRIENDS_PCT",
            "SOLO_PCT",
            "COLLEAGUES_PCT",
            "OTHER_PCT",
            "AGE_RANGE_U18_PCT",
            "AGE_RANGE_18_24_PCT",
            "AGE_RANGE_25_34_PCT",
            "AGE_RANGE_35_44_PCT",
            "AGE_RANGE_45_54_PCT",
            "AGE_RANGE_55_64_PCT",
            "AGE_RANGE_65P_PCT"
            ],
        "pk": ["ID_PLAN","ID_SESSION","DT_ORDER_ITEM_PURCHASED_DAY_UTC","DT_ORDER_ITEM_PURCHASED_HOUR_24H_UTC"],
        "view": "user_insights_metrics_history",
        "strategy": "dedicated",
    }
}