CREATE TABLE fever_partners_history (
    purchase_id   bigint,
    partner_id    bigint,
    partner_name  text
    sync_date     timestamptz
);


CREATE TABLE fever_tickets_history (
    purchase_id                        bigint,
    ticket_id                          bigint,
    status                             text,
    quantity                           bigint,
    validated_quantity                 bigint,
    unitary_price                      double precision,
    surcharge                          double precision,
    discount                           double precision,
    is_invite                          boolean,
    created_date_utc                   text,
    modified_date_utc                  text,
    purchase_date_utc                  text,
    redeemed_date_utc                  text,
    cancellation_date_utc              text,
    cancellation_first_date_utc        text,
    cancellation_type                  text,
    last_transferred_date_utc          text,
    parent_ticket_id                   text,
    rating_comment                     text,
    rating_value                       text,
    booking_questions                  text,
    owner_id                           text,
    owner_email                        text,
    owner_first_name                   text,
    owner_last_name                    text,
    owner_marketing_preference         boolean,
    owner_date_of_birth                text,
    owner_language                     text,
    plan_codes                         text,
    session_id                         bigint,
    session_name                       text,
    session_start_date_utc             text,
    session_end_date_utc               text,
    session_available_tickets          double precision,
    session_capacity                   double precision,
    session_first_purchasable_date_utc text,
    session_is_addon                   boolean,
    session_is_wait_list               boolean,
    venue_name                         text,
    venue_city                         text,
    venue_country                      text,
    venue_timezone                     text
    sync_date                          timestamptz
);


CREATE TABLE fever_purchases_history (
    id                             bigint,
    created_date_utc               timestamptz,
    updated_date_utc               timestamp,
    last_ticket_cancelled_date_utc timestamptz,
    last_ticket_transferred_date_utc timestamptz,
    surcharge                      double precision,
    currency                       text,
    purchase_channel               text,
    payment_method                 text,
    billing_zip_code               text,
    purchase_location_sources      text,
    coupon                         text,
    buyer_id                       bigint,
    buyer_email                    text,
    buyer_first_name               text,
    buyer_last_name                text,
    buyer_date_of_birth            date,
    buyer_language                 text,
    buyer_marketing_preference     text,
    utm_campaign                   text,
    utm_content                    text,
    utm_medium                     text,
    utm_source                     text,
    utm_term                       text,
    utm_referring_domain           text
    sync_date                          timestamptz
);


CREATE TABLE fever_plans_history (
    purchase_id bigint,
    plan_id     bigint,
    plan_name   text,
    launch      timestamp without time zone,
    taxonomies  text,
    gallery_urls text
    sync_date    timestamptz
);

