create table tickets_backup
(
    purchase_id                        bigint,
    ticket_id                          bigint,
    status                             text,
    quantity                           integer,
    validated_quantity                 integer,
    unitary_price                      numeric,
    surcharge                          numeric,
    discount                           numeric,
    is_invite                          boolean,
    created_date_utc                   timestamp,
    modified_date_utc                  timestamp,
    purchase_date_utc                  timestamp,
    redeemed_date_utc                  timestamp,
    cancellation_date_utc              timestamp,
    cancellation_first_date_utc        timestamp,
    cancellation_type                  text,
    last_transferred_date_utc          timestamp,
    parent_ticket_id                   text,
    rating_comment                     text,
    rating_value                       text,
    booking_questions                  text,
    owner_id                           text,
    owner_email                        text,
    owner_first_name                   text,
    owner_last_name                    text,
    owner_marketing_preference         boolean,
    owner_date_of_birth                date,
    owner_language                     text,
    plan_codes                         text,
    session_id                         bigint,
    session_name                       text,
    session_start_date_utc             timestamp,
    session_end_date_utc               timestamp,
    session_available_tickets          numeric,
    session_capacity                   numeric,
    session_first_purchasable_date_utc date,
    session_is_addon                   boolean,
    session_is_wait_list               boolean,
    venue_name                         text,
    venue_city                         text,
    venue_country                      text,
    venue_timezone                     text
);

alter table tickets_backup
    owner to livgolfdb;

create table plans_backup
(
    purchase_id  bigint,
    plan_id      bigint,
    plan_name    text,
    launch       timestamp,
    taxonomies   text,
    gallery_urls text
);

alter table plans_backup
    owner to livgolfdb;

create table partners
(
    purchase_id  bigint,
    partner_id   bigint,
    partner_name text
);

alter table partners
    owner to livgolfdb;

create table plans
(
    purchase_id        bigint,
    plan_id            bigint,
    plan_name          text,
    launch             timestamp,
    taxonomies         text,
    gallery_urls       text,
    ticket_category_id integer
);

alter table plans
    owner to livgolfdb;

create table tickets
(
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
    parent_ticket_id                   double precision,
    rating_comment                     text,
    rating_value                       double precision,
    booking_questions                  text,
    owner_id                           text,
    owner_email                        text,
    owner_first_name                   text,
    owner_last_name                    text,
    owner_marketing_preference         boolean,
    owner_date_of_birth                timestamp,
    owner_language                     text,
    plan_codes                         text,
    session_id                         bigint,
    session_name                       text,
    session_start_date_utc             timestamp,
    session_end_date_utc               timestamp,
    session_available_tickets          double precision,
    session_capacity                   double precision,
    session_first_purchasable_date_utc timestamp,
    session_is_addon                   boolean,
    session_is_wait_list               boolean,
    venue_name                         text,
    venue_city                         text,
    venue_country                      text,
    venue_timezone                     text
);

alter table tickets
    owner to livgolfdb;

create table event_plans
(
    plan_id            bigint,
    plan_name          text,
    event_id           integer,
    ticket_category_id integer
);

alter table event_plans
    owner to livgolfdb;

create index idx_event_plans_plan_id
    on event_plans (plan_id);

create index idx_event_plans_event_id
    on event_plans (event_id);

create table events
(
    event_id         integer
        unique,
    event_name       varchar(1024),
    start_date       date,
    end_date         date,
    venue            varchar(1024),
    planned_capacity integer,
    currency         varchar(64)
);

alter table events
    owner to livgolfdb;

create table ticket_category
(
    category_id integer,
    category    varchar(256)
);

alter table ticket_category
    owner to livgolfdb;

create table event_lrp
(
    event_id    integer,
    category_id integer,
    lrp_volume  numeric(10, 2),
    lrp_revenue numeric(12, 2)
);

alter table event_lrp
    owner to livgolfdb;

create table exchange_rate
(
    currency varchar(32),
    rate     numeric(7, 2)
);

alter table exchange_rate
    owner to livgolfdb;

create table etl_config
(
    job_name             text not null
        primary key,
    last_run_timestamptz timestamp with time zone,
    last_batch_count     integer,
    updated_at           timestamp with time zone default now()
);

alter table etl_config
    owner to livgolfdb;

create table purchases_v1
(
    id                               bigint,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text
);

alter table purchases_v1
    owner to livgolfdb;

create table partners_v1
(
    purchase_id  bigint,
    partner_id   bigint,
    partner_name text
);

alter table partners_v1
    owner to livgolfdb;

create table plans_v1
(
    purchase_id  bigint,
    plan_id      bigint,
    plan_name    text,
    launch       timestamp,
    taxonomies   text,
    gallery_urls text
);

alter table plans_v1
    owner to livgolfdb;

create table tickets_v1
(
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
    redeemed_date_utc                  timestamp,
    cancellation_date_utc              text,
    cancellation_first_date_utc        text,
    cancellation_type                  text,
    last_transferred_date_utc          timestamp,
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
);

alter table tickets_v1
    owner to livgolfdb;

create table order_item_details_adelaide
(
    "Order ID"             integer,
    "Ticket ID"            integer,
    "Order Item ID"        integer,
    "Order Item Pack ID"   integer,
    "Reservation ID"       varchar(255),
    "Business Name"        varchar(255),
    "Business Type"        varchar(255),
    "Purchase date"        timestamp,
    "Purchase hour"        varchar(255),
    "Purchase channel"     varchar(255),
    "Ticket label type"    varchar(255),
    "Ticket label date"    varchar(255),
    "Pack label"           varchar(255),
    "Is add-on"            boolean,
    "QR code"              varchar(255),
    "Event ID"             integer,
    "Event name"           varchar(255),
    "User ID"              integer,
    "User name"            varchar(255),
    "Email"                varchar(255),
    "BQ name"              varchar(255),
    "Phone number"         varchar(255),
    "Country of residence" varchar(255),
    "ZIP code"             varchar(255),
    "Net Price"            double precision,
    "Fees"                 integer,
    "Tax Amount"           double precision,
    "Gross Revenue"        double precision,
    "Discount"             integer,
    "User Payment"         double precision
);

alter table order_item_details_adelaide
    owner to livgolfdb;

create table order_item_details_southafrica
(
    "Order ID"             integer,
    "Ticket ID"            integer,
    "Order Item ID"        integer,
    "Order Item Pack ID"   integer,
    "Reservation ID"       text,
    "Business Name"        text,
    "Business Type"        text,
    "Purchase date"        text,
    "Purchase hour"        text,
    "Purchase channel"     text,
    "Ticket label type"    text,
    "Ticket label date"    text,
    "Pack label"           text,
    "Is add-on"            text,
    "QR code"              text,
    "Event ID"             text,
    "Event name"           text,
    "User ID"              text,
    "User name"            text,
    email                  text,
    "BQ name"              text,
    "Phone number"         text,
    "Country of residence" text,
    "ZIP code"             text,
    "Net Price"            text,
    fees                   text,
    "Tax Amount"           text,
    "Gross Revenue"        text,
    discount               text,
    "User Payment"         text
);

alter table order_item_details_southafrica
    owner to livgolfdb;

create table order_item_details_mexico
(
    "Order ID"             integer,
    "Ticket ID"            integer,
    "Order Item ID"        integer,
    "Order Item Pack ID"   integer,
    "Reservation ID"       text,
    "Business Name"        text,
    "Business Type"        text,
    "Purchase date"        text,
    "Purchase hour"        text,
    "Purchase channel"     text,
    "Ticket label type"    text,
    "Ticket label date"    text,
    "Pack label"           text,
    "Is add-on"            text,
    "QR code"              text,
    "Event ID"             text,
    "Event name"           text,
    "User ID"              text,
    "User name"            text,
    email                  text,
    "BQ name"              text,
    "Phone number"         text,
    "Country of residence" text,
    "ZIP code"             text,
    "Net Price"            text,
    fees                   text,
    "Tax Amount"           text,
    "Gross Revenue"        text,
    discount               text,
    "User Payment"         text
);

alter table order_item_details_mexico
    owner to livgolfdb;

create table etl_config_v3
(
    job_name             text not null
        primary key,
    last_run_timestamptz timestamp with time zone,
    last_batch_count     integer,
    updated_at           timestamp with time zone default now()
);

alter table etl_config_v3
    owner to livgolfdb;

create table fever_tickets_history
(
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
    venue_timezone                     text,
    sync_date                          timestamp with time zone
);

alter table fever_tickets_history
    owner to livgolfdb;

create index idx_fever_tickets_purchase_id
    on fever_tickets_history (purchase_id);

create index idx_fever_tickets_not_cancelled
    on fever_tickets_history (purchase_id)
    where (status <> 'CANCELLED'::text);

create index idx_tickets_history_ticket_id
    on fever_tickets_history (ticket_id);

create index idx_tickets_history_purchase_id
    on fever_tickets_history (purchase_id);

create index idx_tickets_history_ticket_sync_modified
    on fever_tickets_history (ticket_id asc, sync_date desc);

create table fever_purchases_history
(
    id                               bigint,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text,
    pl_geoname_id                    bigint,
    pl_city_name                     text,
    pl_country_code                  text,
    pl_region_code                   text,
    pl_postal_code                   text,
    pl_quality                       text,
    sync_date                        timestamp with time zone default CURRENT_TIMESTAMP
);

alter table fever_purchases_history
    owner to livgolfdb;

create index idx_purchases_history_id
    on fever_purchases_history (id);

create index idx_purchases_history_id_sync_updated
    on fever_purchases_history (id asc, sync_date desc);

create table fever_partners_history
(
    purchase_id  bigint,
    partner_id   bigint,
    partner_name text,
    sync_date    timestamp with time zone
);

alter table fever_partners_history
    owner to livgolfdb;

create index idx_partners_history_purchase_id
    on fever_partners_history (purchase_id);

create index idx_partners_history_purchase_sync
    on fever_partners_history (purchase_id asc, sync_date desc);

create table fever_plans_history
(
    purchase_id  bigint,
    plan_id      bigint,
    plan_name    text,
    launch       timestamp,
    taxonomies   text,
    gallery_urls text,
    sync_date    timestamp with time zone
);

alter table fever_plans_history
    owner to livgolfdb;

create index idx_fever_plans_purchase_id
    on fever_plans_history (purchase_id);

create index idx_fever_plans_plan_id
    on fever_plans_history (plan_id);

create index idx_plans_history_purchase_id
    on fever_plans_history (purchase_id);

create index idx_plans_history_purchase_sync
    on fever_plans_history (purchase_id asc, sync_date desc);

create table fever_purchases
(
    id                               bigint not null
        constraint pk_fever_purchases
            primary key,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text,
    pl_geoname_id                    bigint,
    pl_city_name                     text,
    pl_country_code                  text,
    pl_region_code                   text,
    pl_postal_code                   text,
    pl_quality                       text,
    sync_date                        timestamp with time zone
);

alter table fever_purchases
    owner to livgolfdb;

create table fever_partners
(
    purchase_id  bigint not null
        constraint pk_fever_partners
            primary key,
    partner_id   bigint,
    partner_name text,
    sync_date    timestamp with time zone
);

alter table fever_partners
    owner to livgolfdb;

create table fever_plans
(
    purchase_id  bigint not null
        constraint pk_fever_plans
            primary key,
    plan_id      bigint,
    plan_name    text,
    launch       timestamp,
    taxonomies   text,
    gallery_urls text,
    sync_date    timestamp with time zone
);

alter table fever_plans
    owner to livgolfdb;

create index fever_plans_purchase_id_idx
    on fever_plans (purchase_id);

create index fever_plans_plan_id_idx
    on fever_plans (plan_id);

create table fever_tickets
(
    purchase_id                        bigint,
    ticket_id                          bigint not null
        constraint pk_fever_tickets
            primary key,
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
    venue_timezone                     text,
    sync_date                          timestamp with time zone
);

alter table fever_tickets
    owner to livgolfdb;

create index fever_tickets_purchase_id_idx
    on fever_tickets (purchase_id);

create index fever_tickets_purchase_id_idx1
    on fever_tickets (purchase_id)
    where (status <> 'CANCELLED'::text);

create table temp_ticket
(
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
    redeemed_date_utc                  timestamp,
    cancellation_date_utc              text,
    cancellation_first_date_utc        text,
    cancellation_type                  text,
    last_transferred_date_utc          timestamp,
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
);

alter table temp_ticket
    owner to livgolfdb;

create table order_item_details_2025_10_02
(
    orderid                bigint,
    ticketid               bigint,
    "Order Item ID"        integer,
    "Order Item Pack ID"   integer,
    "Reservation ID"       text,
    "Business Name"        text,
    "Business Type"        text,
    "Purchase date"        text,
    "Purchase hour"        text,
    "Purchase channel"     text,
    "Ticket label type"    text,
    "Ticket label date"    text,
    "Pack label"           text,
    "Is add-on"            text,
    "QR code"              text,
    "Event ID"             integer,
    "Event name"           text,
    "User ID"              integer,
    "User name"            text,
    email                  text,
    "BQ name"              text,
    "Phone number"         text,
    "Country of residence" text,
    "ZIP code"             text,
    "Net Price"            text,
    fees                   text,
    "Tax Amount"           text,
    "Gross Revenue"        text,
    discount               text,
    "User Payment"         text
);

alter table order_item_details_2025_10_02
    owner to livgolfdb;

create table tickets_backup_1
(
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
);

alter table tickets_backup_1
    owner to livgolfdb;

create table plans_backup_1
(
    purchase_id  bigint,
    plan_id      bigint,
    plan_name    text,
    launch       timestamp,
    taxonomies   text,
    gallery_urls text
);

alter table plans_backup_1
    owner to livgolfdb;

create table purchases_backup_1
(
    id                               bigint,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text
);

alter table purchases_backup_1
    owner to livgolfdb;

create table fever_sessions
(
    session_id                 bigint not null
        primary key,
    session_name               text,
    available_tickets          bigint,
    capacity                   bigint,
    end_date_utc               timestamp,
    first_purchasable_date_utc timestamp,
    is_addon                   boolean,
    is_wait_list               boolean,
    start_date_utc             timestamp,
    venue_city                 text,
    venue_country              text,
    venue_name                 text,
    venue_timezone             text,
    session_days               integer
);

alter table fever_sessions
    owner to livgolfdb;

create table test_purchases
(
    id                               bigint not null,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text,
    pl_city_name                     text,
    pl_country_code                  text,
    pl_region_code                   text,
    pl_postal_code                   text,
    pl_quality                       text,
    constraint unique_purchase_key
        unique (id, pl_city_name, pl_country_code, pl_region_code, pl_postal_code, pl_quality)
);

alter table test_purchases
    owner to livgolfdb;

create table test_purchases_history
(
    id                               bigint,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text,
    pl_city_name                     text,
    pl_country_code                  text,
    pl_region_code                   text,
    pl_postal_code                   text,
    pl_quality                       text,
    sync_date                        timestamp with time zone default CURRENT_TIMESTAMP
);

alter table test_purchases_history
    owner to livgolfdb;

create table backup_fever_purchases_history
(
    id                               bigint,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text
);

alter table backup_fever_purchases_history
    owner to livgolfdb;

create table backup_fever_purchases
(
    id                               bigint not null
        primary key,
    created_date_utc                 timestamp with time zone,
    updated_date_utc                 timestamp,
    last_ticket_cancelled_date_utc   timestamp with time zone,
    last_ticket_transferred_date_utc timestamp with time zone,
    surcharge                        double precision,
    currency                         text,
    purchase_channel                 text,
    payment_method                   text,
    billing_zip_code                 text,
    purchase_location_sources        text,
    coupon                           text,
    buyer_id                         bigint,
    buyer_email                      text,
    buyer_first_name                 text,
    buyer_last_name                  text,
    buyer_date_of_birth              date,
    buyer_language                   text,
    buyer_marketing_preference       text,
    utm_campaign                     text,
    utm_content                      text,
    utm_medium                       text,
    utm_source                       text,
    utm_term                         text,
    utm_referring_domain             text
);

alter table backup_fever_purchases
    owner to livgolfdb;

create table countries
(
    country_code char(2)      not null
        primary key,
    country_name varchar(100) not null,
    iso3_code    char(3),
    numeric_code char(3)
);

alter table countries
    owner to livgolfdb;

create table orders_adelaide_export
(
    order_id             bigint,
    ticket_id            bigint,
    order_item_id        bigint,
    order_item_pack_id   bigint,
    reservation_id       text,
    business_name        text,
    business_type        text,
    purchase_date        text,
    purchase_hour        text,
    purchase_channel     text,
    ticket_label_type    text,
    ticket_label_date    text,
    pack_label           text,
    is_add_on            text,
    qr_code              text,
    event_id             bigint,
    event_name           text,
    user_id              bigint,
    user_name            text,
    email                text,
    bq_name              text,
    phone_number         text,
    country_of_residence text,
    zip_code             text,
    net_price            numeric(10, 2),
    fees                 numeric(10, 2),
    tax_amount           numeric(10, 2),
    gross_revenue        numeric(10, 2),
    discount             numeric(10, 2),
    user_payment         numeric(10, 2)
);

alter table orders_adelaide_export
    owner to livgolfdb;

create table order_purchase_location_dump
(
    order_id       integer not null,
    plan_id        integer not null,
    plan_name      varchar(255),
    session_label  varchar(255),
    payment_method varchar(100),
    channel_type   varchar(100),
    country        varchar(255),
    city           varchar(255)
);

alter table order_purchase_location_dump
    owner to livgolfdb;

create index order_purchase_location_dump_order_id__index
    on order_purchase_location_dump (order_id);

create index order_purchase_location_dump_order_id_session_label_index
    on order_purchase_location_dump (order_id, session_label);

create index order_purchase_location_dump_plan_id__index
    on order_purchase_location_dump (plan_id);

create table fever_sessions_backup_20250124
(
    session_id                 bigint not null
        primary key,
    session_name               text,
    available_tickets          bigint,
    capacity                   bigint,
    end_date_utc               timestamp,
    first_purchasable_date_utc timestamp,
    is_addon                   boolean,
    is_wait_list               boolean,
    start_date_utc             timestamp,
    venue_city                 text,
    venue_country              text,
    venue_name                 text,
    venue_timezone             text,
    session_days               integer
);

alter table fever_sessions_backup_20250124
    owner to livgolfdb;

create table fever_sessions_backup_pk
(
    session_id                 bigint not null,
    session_name               text,
    available_tickets          bigint,
    capacity                   bigint,
    end_date_utc               timestamp,
    first_purchasable_date_utc timestamp,
    is_addon                   boolean,
    is_wait_list               boolean,
    start_date_utc             timestamp,
    venue_city                 text,
    venue_country              text,
    venue_name                 text,
    venue_timezone             text
);

alter table fever_sessions_backup_pk
    owner to livgolfdb;

create table dim_course_and_country_info_ns
(
    "locationRecentive" varchar(50),
    "taxPercent"        real,
    "locationLiv"       varchar(50),
    currency            varchar(50),
    fxrate              real,
    flag_url            varchar(128),
    series_code         varchar(50),
    "imageLIV_url"      varchar(50),
    course_name         varchar(50),
    add_hosp_tax        real
);

alter table dim_course_and_country_info_ns
    owner to livgolfdb;

create table dim_fx_rates
(
    season                  integer,
    currency_code           varchar(50),
    currency_description    varchar(50),
    iso_code                varchar(50),
    exchange_rate_pull_date varchar(50),
    exchange_rate_to_usd    real
);

alter table dim_fx_rates
    owner to livgolfdb;

create table event_info_ns
(
    season           integer,
    event_number     integer,
    event_id         integer,
    planned_capacity varchar(50),
    liv_location     varchar(50),
    course_name      varchar(50),
    series_code      varchar
);

alter table event_info_ns
    owner to livgolfdb;

create table dim_th_event_id_to_series_code
(
    "TH_event_id" integer,
    series_code   varchar(50)
);

alter table dim_th_event_id_to_series_code
    owner to livgolfdb;

create table master_plans
(
    plan_id           bigint,
    plan_name         text,
    partner_id        bigint,
    partner_name      text,
    currency          text,
    city              text,
    state             text,
    venue             text,
    slug              text,
    external_provider text,
    sessions          text,
    gallery_urls      text,
    gallery_count     bigint,
    taxonomy_names    text,
    taxonomy_ids      text,
    taxonomy_count    bigint
);

alter table master_plans
    owner to livgolfdb;

create table order_sales_session_temp
(
    session_id                 bigint,
    session_name               text,
    available_tickets          double precision,
    capacity                   double precision,
    end_date_utc               timestamp with time zone,
    first_purchasable_date_utc timestamp,
    is_addon                   boolean,
    is_wait_list               boolean,
    start_date_utc             timestamp with time zone,
    venue_city                 text,
    venue_country              text,
    venue_name                 text,
    venue_timezone             text,
    session_days               bigint
);

alter table order_sales_session_temp
    owner to livgolfdb;

CREATE TABLE geonames_history (
    geoname_id          BIGINT,
    name                VARCHAR(500),
    asciiname           TEXT,
    alternatenames      TEXT,
    latitude            DOUBLE PRECISION,
    longitude           DOUBLE PRECISION,
    feature_class       VARCHAR(1),
    feature_code        VARCHAR(10),
    country_code        VARCHAR(2),
    cc2                 VARCHAR(255),
    admin1_code         VARCHAR(255),
    admin2_code         VARCHAR(255),
    admin3_code         VARCHAR(255),
    admin4_code         VARCHAR(255),
    population          BIGINT,
    elevation           INTEGER,
    dem                 INTEGER,
    timezone            VARCHAR(80),
    modification_date   DATE,
    sync_date           TIMESTAMP WITH TIME ZONE,
    is_deleted          BOOLEAN DEFAULT FALSE
);


alter table geonames_history
    owner to livgolfdb;

create index geonames_geoname_id_idx
    on geonames_history (geoname_id);

create index geonames_sync_date_idx
    on geonames_history (sync_date);

CREATE TABLE geonames (
    geoname_id BIGINT PRIMARY KEY,
    name VARCHAR(255),
    asciiname VARCHAR(255),
    alternatenames TEXT,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    feature_class CHAR(1),
    feature_code VARCHAR(10),
    country_code VARCHAR(2),
    cc2 VARCHAR(255),
    admin1_code VARCHAR(255),
    admin2_code VARCHAR(255),
    admin3_code VARCHAR(255),
    admin4_code VARCHAR(255),
    population BIGINT,
    elevation BIGINT,
    dem BIGINT,
    timezone VARCHAR(80),
    modification_date DATE,
    sync_date TIMESTAMPTZ,
    is_deleted BOOLEAN
);

alter table geonames
    owner to livgolfdb;

create view vw_event_purchase_temp
            (event_id, event_name, currency, plan_id, plan_name, ticket_category_id, purchase_id, ticket_id, status,
             quantity, unitary_price, surcharge, discount, created_date_utc, purchase_date_utc, session_id,
             session_is_addon, session_is_wait_list, session_available_tickets, order_revenue, order_revenue_usd)
as
SELECT e.event_id,
       e.event_name,
       e.currency,
       ep.plan_id,
       ep.plan_name,
       ep.ticket_category_id,
       t.purchase_id,
       t.ticket_id,
       t.status,
       t.quantity,
       t.unitary_price,
       t.surcharge,
       t.discount,
       t.created_date_utc,
       t.purchase_date_utc,
       t.session_id,
       t.session_is_addon,
       t.session_is_wait_list,
       t.session_available_tickets,
       t.unitary_price * t.quantity::numeric + t.surcharge             AS order_revenue,
       (t.unitary_price * t.quantity::numeric + t.surcharge) / er.rate AS order_revenue_usd
FROM tickets_backup t
         JOIN plans_backup p ON t.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         JOIN exchange_rate er ON e.currency::text = er.currency::text;

alter table vw_event_purchase_temp
    owner to livgolfdb;

create view vw_event_purchase_tmp
            (event_id, event_name, currency, plan_id, plan_name, ticket_category_id, purchase_id, ticket_id, status,
             quantity, unitary_price, surcharge, discount, created_date_utc, purchase_date_utc, session_id,
             session_is_addon, session_is_wait_list, session_available_tickets, order_revenue, order_revenue_usd,
             session_name, session_end_date_utc, session_start_date_utc, session_days)
as
SELECT e.event_id,
       e.event_name,
       e.currency,
       ep.plan_id,
       ep.plan_name,
       ep.ticket_category_id,
       t.purchase_id,
       t.ticket_id,
       t.status,
       t.quantity,
       t.unitary_price,
       t.surcharge,
       t.discount,
       t.created_date_utc,
       t.purchase_date_utc,
       t.session_id,
       t.session_is_addon,
       t.session_is_wait_list,
       t.session_available_tickets,
       t.unitary_price * t.quantity::double precision + t.surcharge                               AS order_revenue,
       (t.unitary_price * t.quantity::double precision + t.surcharge) / er.rate::double precision AS order_revenue_usd,
       t.session_name,
       t.session_end_date_utc,
       t.session_start_date_utc,
       t.session_end_date_utc::date - t.session_start_date_utc::date                              AS session_days
FROM tickets_v1 t
         JOIN plans_v1 p ON t.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         JOIN exchange_rate er ON e.currency::text = er.currency::text
WHERE t.status <> 'CANCELLED'::text;

alter table vw_event_purchase_tmp
    owner to livgolfdb;

create view vw_aggregate_orders_by_plan_tmp
            (event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, plan_id, plan_name,
             lrp_volume, lrp_revenue, ticket_sold_count, order_count, planned_capacity, total_revenue,
             total_revenue_usd, available_tickets, lrp_percentage, ticket_sold_percentage)
as
SELECT e.event_id,
       e.event_name,
       e.start_date                                                                   AS event_start_date,
       e.venue,
       e.currency,
       er.rate                                                                        AS currency_rate,
       el.category_id,
       a.plan_id,
       a.plan_name,
       el.lrp_volume,
       el.lrp_revenue,
       COALESCE(a.ticket_sold_count, 0::numeric)                                      AS ticket_sold_count,
       COALESCE(a.order_count, 0::bigint)                                             AS order_count,
       e.planned_capacity,
       a.total_revenue::numeric(18, 2)                                                AS total_revenue,
       a.total_revenue_usd::numeric(18, 2)                                            AS total_revenue_usd,
       a.available_tickets,
       a.total_revenue_usd / el.lrp_revenue::double precision * 100::double precision AS lrp_percentage,
       (a.ticket_sold_count * 100::numeric)::double precision /
       (a.ticket_sold_count::double precision + a.available_tickets)                  AS ticket_sold_percentage
FROM (SELECT vw_event_purchase_tmp.event_id,
             vw_event_purchase_tmp.event_name,
             vw_event_purchase_tmp.plan_id,
             vw_event_purchase_tmp.plan_name,
             vw_event_purchase_tmp.ticket_category_id,
             sum(vw_event_purchase_tmp.quantity * vw_event_purchase_tmp.session_days) AS ticket_sold_count,
             count(*)                                                                 AS order_count,
             sum(vw_event_purchase_tmp.order_revenue)                                 AS total_revenue,
             sum(vw_event_purchase_tmp.order_revenue_usd)                             AS total_revenue_usd,
             min(vw_event_purchase_tmp.session_available_tickets)                     AS available_tickets
      FROM vw_event_purchase_tmp
      WHERE vw_event_purchase_tmp.session_is_addon = false
      GROUP BY vw_event_purchase_tmp.event_id, vw_event_purchase_tmp.event_name, vw_event_purchase_tmp.plan_id,
               vw_event_purchase_tmp.plan_name, vw_event_purchase_tmp.ticket_category_id) a
         RIGHT JOIN event_lrp el ON a.event_id = el.event_id AND a.ticket_category_id = el.category_id
         RIGHT JOIN events e ON el.event_id = e.event_id
         RIGHT JOIN exchange_rate er ON e.currency::text = er.currency::text
ORDER BY e.event_id, el.category_id, a.plan_id;

alter table vw_aggregate_orders_by_plan_tmp
    owner to livgolfdb;

create view vw_aggregate_by_plan_type_tmp
            (event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume,
             lrp_revenue, planned_capacity, ticket_sold_count, order_count, total_revenue, total_revenue_usd,
             available_tickets, lrp_percentage, ticket_sold_percentage)
as
SELECT event_id,
       event_name,
       event_start_date,
       venue,
       currency,
       currency_rate,
       category_id,
       lrp_volume,
       lrp_revenue,
       planned_capacity,
       sum(ticket_sold_count)                                              AS ticket_sold_count,
       sum(order_count)                                                    AS order_count,
       COALESCE(sum(total_revenue), 0::numeric)                            AS total_revenue,
       COALESCE(sum(total_revenue_usd), 0::numeric)                        AS total_revenue_usd,
       COALESCE(sum(available_tickets)::numeric, 0::numeric)               AS available_tickets,
       sum(total_revenue_usd) / lrp_revenue * 100::numeric                 AS lrp_percentage,
       (sum(ticket_sold_count) * 100::numeric)::double precision /
       (sum(ticket_sold_count)::double precision + sum(available_tickets)) AS ticket_sold_percentage
FROM vw_aggregate_orders_by_plan_tmp
GROUP BY event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume, lrp_revenue,
         planned_capacity;

alter table vw_aggregate_by_plan_type_tmp
    owner to livgolfdb;

create view vw_aggregate_by_event_tmp
            (event_id, event_name, event_start_date, venue, currency, currency_rate, planned_capacity, ga_lrp_volume,
             ga_lrp_revenue, ga_tickets_sold, ga_tickets_available, ga_order_count, ga_revenue_usd, ga_lrp_percentage,
             ga_ticket_sold_percentage, pr_lrp_volume, pr_lrp_revenue, pr_tickets_sold, pr_tickets_available,
             pr_order_count, pr_revenue_usd, pr_lrp_percentage, pr_ticket_sold_percentage, total_tickets_sold,
             total_revenue_usd, total_revenue, total_lrp, total_lrp_percentage)
as
SELECT ga.event_id,
       ga.event_name,
       ga.event_start_date,
       ga.venue,
       ga.currency,
       ga.currency_rate,
       ga.planned_capacity,
       ga.lrp_volume                                                                                    AS ga_lrp_volume,
       ga.lrp_revenue                                                                                   AS ga_lrp_revenue,
       ga.ticket_sold_count                                                                             AS ga_tickets_sold,
       ga.available_tickets                                                                             AS ga_tickets_available,
       ga.order_count                                                                                   AS ga_order_count,
       ga.total_revenue_usd                                                                             AS ga_revenue_usd,
       COALESCE(ga.lrp_percentage, 0::numeric)                                                          AS ga_lrp_percentage,
       COALESCE(ga.ticket_sold_percentage::numeric, 0::numeric)                                         AS ga_ticket_sold_percentage,
       pr.lrp_volume                                                                                    AS pr_lrp_volume,
       pr.lrp_revenue                                                                                   AS pr_lrp_revenue,
       pr.ticket_sold_count                                                                             AS pr_tickets_sold,
       pr.available_tickets                                                                             AS pr_tickets_available,
       pr.order_count                                                                                   AS pr_order_count,
       pr.total_revenue_usd                                                                             AS pr_revenue_usd,
       COALESCE(pr.lrp_percentage, 0::numeric)                                                          AS pr_lrp_percentage,
       COALESCE(pr.ticket_sold_percentage::numeric, 0::numeric)                                         AS pr_ticket_sold_percentage,
       ga.ticket_sold_count + pr.ticket_sold_count                                                      AS total_tickets_sold,
       ga.total_revenue_usd + pr.total_revenue_usd                                                      AS total_revenue_usd,
       ga.total_revenue + pr.total_revenue                                                              AS total_revenue,
       ga.lrp_revenue + pr.lrp_revenue                                                                  AS total_lrp,
       (ga.total_revenue_usd + pr.total_revenue_usd) / (ga.lrp_revenue + pr.lrp_revenue) *
       100::numeric                                                                                     AS total_lrp_percentage
FROM vw_aggregate_by_plan_type_tmp ga
         JOIN vw_aggregate_by_plan_type_tmp pr
              ON ga.event_id = pr.event_id AND ga.category_id = 1 AND pr.category_id = 3
ORDER BY ga.event_id;

alter table vw_aggregate_by_event_tmp
    owner to livgolfdb;

create view vw_fever_partners(purchase_id, partner_id, partner_name, sync_date) as
WITH ranked AS (SELECT t.purchase_id,
                       t.partner_id,
                       t.partner_name,
                       t.sync_date,
                       row_number() OVER (PARTITION BY t.purchase_id ORDER BY t.sync_date DESC) AS rn
                FROM fever_partners_history t)
SELECT purchase_id,
       partner_id,
       partner_name,
       sync_date
FROM ranked
WHERE rn = 1;

alter table vw_fever_partners
    owner to livgolfdb;

create view vw_fever_purchases
            (id, created_date_utc, updated_date_utc, last_ticket_cancelled_date_utc, last_ticket_transferred_date_utc,
             surcharge, currency, purchase_channel, payment_method, billing_zip_code, purchase_location_sources, coupon,
             buyer_id, buyer_email, buyer_first_name, buyer_last_name, buyer_date_of_birth, buyer_language,
             buyer_marketing_preference, utm_campaign, utm_content, utm_medium, utm_source, utm_term,
             utm_referring_domain, pl_geoname_id, pl_city_name, pl_country_code, pl_region_code, pl_postal_code, pl_quality,sync_date)
as
WITH ranked AS (SELECT t.id,
                       t.created_date_utc,
                       t.updated_date_utc,
                       t.last_ticket_cancelled_date_utc,
                       t.last_ticket_transferred_date_utc,
                       t.surcharge,
                       t.currency,
                       t.purchase_channel,
                       t.payment_method,
                       t.billing_zip_code,
                       t.purchase_location_sources,
                       t.coupon,
                       t.buyer_id,
                       t.buyer_email,
                       t.buyer_first_name,
                       t.buyer_last_name,
                       t.buyer_date_of_birth,
                       t.buyer_language,
                       t.buyer_marketing_preference,
                       t.utm_campaign,
                       t.utm_content,
                       t.utm_medium,
                       t.utm_source,
                       t.utm_term,
                       t.utm_referring_domain,
                       t.pl_geoname_id,
                       t.pl_city_name,
                       t.pl_country_code,
                       t.pl_region_code,
                       t.pl_postal_code,
                       t.pl_quality,
                       t.sync_date,
                       row_number() OVER (PARTITION BY t.id ORDER BY t.sync_date DESC) AS rn
                FROM fever_purchases_history t)
SELECT id,
       created_date_utc,
       updated_date_utc,
       last_ticket_cancelled_date_utc,
       last_ticket_transferred_date_utc,
       surcharge,
       currency,
       purchase_channel,
       payment_method,
       billing_zip_code,
       purchase_location_sources,
       coupon,
       buyer_id,
       buyer_email,
       buyer_first_name,
       buyer_last_name,
       buyer_date_of_birth,
       buyer_language,
       buyer_marketing_preference,
       utm_campaign,
       utm_content,
       utm_medium,
       utm_source,
       utm_term,
       utm_referring_domain,
       pl_geoname_id,
       pl_city_name,
       pl_country_code,
       pl_region_code,
       pl_postal_code,
       pl_quality,
       sync_date
FROM ranked
WHERE rn = 1;

alter table vw_fever_purchases
    owner to livgolfdb;

create view vw_fever_plans (purchase_id, plan_id, plan_name, launch, taxonomies, gallery_urls, sync_date) as
WITH ranked AS (SELECT t.purchase_id,
                       t.plan_id,
                       t.plan_name,
                       t.launch,
                       t.taxonomies,
                       t.gallery_urls,
                       t.sync_date,
                       row_number() OVER (PARTITION BY t.purchase_id ORDER BY t.sync_date DESC) AS rn
                FROM fever_plans_history t)
SELECT purchase_id,
       plan_id,
       plan_name,
       launch,
       taxonomies,
       gallery_urls,
       sync_date
FROM ranked
WHERE rn = 1;

alter table vw_fever_plans
    owner to livgolfdb;

create view vw_fever_tickets
            (purchase_id, ticket_id, status, quantity, validated_quantity, unitary_price, surcharge, discount,
             is_invite, created_date_utc, modified_date_utc, purchase_date_utc, redeemed_date_utc,
             cancellation_date_utc, cancellation_first_date_utc, cancellation_type, last_transferred_date_utc,
             parent_ticket_id, rating_comment, rating_value, booking_questions, owner_id, owner_email, owner_first_name,
             owner_last_name, owner_marketing_preference, owner_date_of_birth, owner_language, plan_codes, session_id,
             session_name, session_start_date_utc, session_end_date_utc, session_available_tickets, session_capacity,
             session_first_purchasable_date_utc, session_is_addon, session_is_wait_list, venue_name, venue_city,
             venue_country, venue_timezone, sync_date)
as
WITH ranked AS (SELECT t.purchase_id,
                       t.ticket_id,
                       t.status,
                       t.quantity,
                       t.validated_quantity,
                       t.unitary_price,
                       t.surcharge,
                       t.discount,
                       t.is_invite,
                       t.created_date_utc,
                       t.modified_date_utc,
                       t.purchase_date_utc,
                       t.redeemed_date_utc,
                       t.cancellation_date_utc,
                       t.cancellation_first_date_utc,
                       t.cancellation_type,
                       t.last_transferred_date_utc,
                       t.parent_ticket_id,
                       t.rating_comment,
                       t.rating_value,
                       t.booking_questions,
                       t.owner_id,
                       t.owner_email,
                       t.owner_first_name,
                       t.owner_last_name,
                       t.owner_marketing_preference,
                       t.owner_date_of_birth,
                       t.owner_language,
                       t.plan_codes,
                       t.session_id,
                       t.session_name,
                       t.session_start_date_utc,
                       t.session_end_date_utc,
                       t.session_available_tickets,
                       t.session_capacity,
                       t.session_first_purchasable_date_utc,
                       t.session_is_addon,
                       t.session_is_wait_list,
                       t.venue_name,
                       t.venue_city,
                       t.venue_country,
                       t.venue_timezone,
                       t.sync_date,
                       row_number() OVER (PARTITION BY t.ticket_id ORDER BY t.sync_date DESC) AS rn
                FROM fever_tickets_history t)
SELECT purchase_id,
       ticket_id,
       status,
       quantity,
       validated_quantity,
       unitary_price,
       surcharge,
       discount,
       is_invite,
       created_date_utc,
       modified_date_utc,
       purchase_date_utc,
       redeemed_date_utc,
       cancellation_date_utc,
       cancellation_first_date_utc,
       cancellation_type,
       last_transferred_date_utc,
       parent_ticket_id,
       rating_comment,
       rating_value,
       booking_questions,
       owner_id,
       owner_email,
       owner_first_name,
       owner_last_name,
       owner_marketing_preference,
       owner_date_of_birth,
       owner_language,
       plan_codes,
       session_id,
       session_name,
       session_start_date_utc,
       session_end_date_utc,
       session_available_tickets,
       session_capacity,
       session_first_purchasable_date_utc,
       session_is_addon,
       session_is_wait_list,
       venue_name,
       venue_city,
       venue_country,
       venue_timezone,
       sync_date
FROM ranked
WHERE rn = 1;

alter table vw_fever_tickets
    owner to livgolfdb;

create view vw_event_purchase
            (event_id, event_name, currency, plan_id, plan_name, ticket_category_id, purchase_id, ticket_id, status,
             quantity, unitary_price, surcharge, discount, created_date_utc, purchase_date_utc, session_id,
             session_is_addon, session_is_wait_list, session_available_tickets, order_revenue, order_revenue_usd,
             session_name, session_end_date_utc, session_start_date_utc, session_days)
as
SELECT e.event_id,
       e.event_name,
       e.currency,
       ep.plan_id,
       ep.plan_name,
       ep.ticket_category_id,
       t.purchase_id,
       t.ticket_id,
       t.status,
       t.quantity,
       t.unitary_price,
       t.surcharge,
       t.discount,
       t.created_date_utc,
       t.purchase_date_utc,
       t.session_id,
       t.session_is_addon,
       t.session_is_wait_list,
       t.session_available_tickets,
       t.unitary_price * t.quantity::double precision + t.surcharge                               AS order_revenue,
       (t.unitary_price * t.quantity::double precision + t.surcharge) / er.rate::double precision AS order_revenue_usd,
       t.session_name,
       t.session_end_date_utc,
       t.session_start_date_utc,
       COALESCE(get_session_days(t.session_name, t.session_start_date_utc::timestamp without time zone,
                                 t.session_end_date_utc::timestamp without time zone), 1)         AS session_days
FROM fever_tickets t
         JOIN fever_plans p ON t.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         JOIN exchange_rate er ON e.currency::text = er.currency::text
WHERE t.status <> 'CANCELLED'::text;

alter table vw_event_purchase
    owner to livgolfdb;

create view vw_aggregate_orders_by_plan
            (event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, plan_id, plan_name,
             lrp_volume, lrp_revenue, ticket_sold_count, order_count, planned_capacity, total_revenue,
             total_revenue_usd, available_tickets, lrp_percentage, ticket_sold_percentage)
as
SELECT e.event_id,
       e.event_name,
       e.start_date                                                                   AS event_start_date,
       e.venue,
       e.currency,
       er.rate                                                                        AS currency_rate,
       el.category_id,
       a.plan_id,
       a.plan_name,
       el.lrp_volume,
       el.lrp_revenue,
       COALESCE(a.ticket_sold_count, 0::numeric)                                      AS ticket_sold_count,
       COALESCE(a.order_count, 0::bigint)                                             AS order_count,
       e.planned_capacity,
       a.total_revenue::numeric(18, 2)                                                AS total_revenue,
       a.total_revenue_usd::numeric(18, 2)                                            AS total_revenue_usd,
       a.available_tickets,
       a.total_revenue_usd / el.lrp_revenue::double precision * 100::double precision AS lrp_percentage,
       (a.ticket_sold_count * 100::numeric)::double precision /
       (a.ticket_sold_count::double precision + a.available_tickets)                  AS ticket_sold_percentage
FROM (SELECT vw_event_purchase.event_id,
             vw_event_purchase.event_name,
             vw_event_purchase.plan_id,
             vw_event_purchase.plan_name,
             vw_event_purchase.ticket_category_id,
             sum(vw_event_purchase.quantity * vw_event_purchase.session_days) AS ticket_sold_count,
             count(*)                                                         AS order_count,
             sum(vw_event_purchase.order_revenue)                             AS total_revenue,
             sum(vw_event_purchase.order_revenue_usd)                         AS total_revenue_usd,
             min(vw_event_purchase.session_available_tickets)                 AS available_tickets
      FROM vw_event_purchase
      WHERE vw_event_purchase.session_is_addon = false
      GROUP BY vw_event_purchase.event_id, vw_event_purchase.event_name, vw_event_purchase.plan_id,
               vw_event_purchase.plan_name, vw_event_purchase.ticket_category_id) a
         RIGHT JOIN event_lrp el ON a.event_id = el.event_id AND a.ticket_category_id = el.category_id
         RIGHT JOIN events e ON el.event_id = e.event_id
         RIGHT JOIN exchange_rate er ON e.currency::text = er.currency::text
ORDER BY e.event_id, el.category_id, a.plan_id;

alter table vw_aggregate_orders_by_plan
    owner to livgolfdb;

create view vw_aggregate_by_plan_type
            (event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume,
             lrp_revenue, planned_capacity, ticket_sold_count, order_count, total_revenue, total_revenue_usd,
             available_tickets, lrp_percentage, ticket_sold_percentage)
as
SELECT event_id,
       event_name,
       event_start_date,
       venue,
       currency,
       currency_rate,
       category_id,
       lrp_volume,
       lrp_revenue,
       planned_capacity,
       sum(ticket_sold_count)                                              AS ticket_sold_count,
       sum(order_count)                                                    AS order_count,
       COALESCE(sum(total_revenue), 0::numeric)                            AS total_revenue,
       COALESCE(sum(total_revenue_usd), 0::numeric)                        AS total_revenue_usd,
       COALESCE(sum(available_tickets)::numeric, 0::numeric)               AS available_tickets,
       sum(total_revenue_usd) / lrp_revenue * 100::numeric                 AS lrp_percentage,
       (sum(ticket_sold_count) * 100::numeric)::double precision /
       (sum(ticket_sold_count)::double precision + sum(available_tickets)) AS ticket_sold_percentage
FROM vw_aggregate_orders_by_plan
GROUP BY event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume, lrp_revenue,
         planned_capacity;

alter table vw_aggregate_by_plan_type
    owner to livgolfdb;

create view vw_aggregate_by_event
            (event_id, event_name, event_start_date, venue, currency, currency_rate, planned_capacity, ga_lrp_volume,
             ga_lrp_revenue, ga_tickets_sold, ga_tickets_available, ga_order_count, ga_revenue_usd, ga_lrp_percentage,
             ga_ticket_sold_percentage, pr_lrp_volume, pr_lrp_revenue, pr_tickets_sold, pr_tickets_available,
             pr_order_count, pr_revenue_usd, pr_lrp_percentage, pr_ticket_sold_percentage, total_tickets_sold,
             total_revenue_usd, total_revenue, total_lrp, total_lrp_percentage)
as
SELECT ga.event_id,
       ga.event_name,
       ga.event_start_date,
       ga.venue,
       ga.currency,
       ga.currency_rate,
       ga.planned_capacity,
       ga.lrp_volume                                                                                    AS ga_lrp_volume,
       ga.lrp_revenue                                                                                   AS ga_lrp_revenue,
       ga.ticket_sold_count                                                                             AS ga_tickets_sold,
       ga.available_tickets                                                                             AS ga_tickets_available,
       ga.order_count                                                                                   AS ga_order_count,
       ga.total_revenue_usd                                                                             AS ga_revenue_usd,
       COALESCE(ga.lrp_percentage, 0::numeric)                                                          AS ga_lrp_percentage,
       COALESCE(ga.ticket_sold_percentage::numeric, 0::numeric)                                         AS ga_ticket_sold_percentage,
       pr.lrp_volume                                                                                    AS pr_lrp_volume,
       pr.lrp_revenue                                                                                   AS pr_lrp_revenue,
       pr.ticket_sold_count                                                                             AS pr_tickets_sold,
       pr.available_tickets                                                                             AS pr_tickets_available,
       pr.order_count                                                                                   AS pr_order_count,
       pr.total_revenue_usd                                                                             AS pr_revenue_usd,
       COALESCE(pr.lrp_percentage, 0::numeric)                                                          AS pr_lrp_percentage,
       COALESCE(pr.ticket_sold_percentage::numeric, 0::numeric)                                         AS pr_ticket_sold_percentage,
       ga.ticket_sold_count + pr.ticket_sold_count                                                      AS total_tickets_sold,
       ga.total_revenue_usd + pr.total_revenue_usd                                                      AS total_revenue_usd,
       ga.total_revenue + pr.total_revenue                                                              AS total_revenue,
       ga.lrp_revenue + pr.lrp_revenue                                                                  AS total_lrp,
       (ga.total_revenue_usd + pr.total_revenue_usd) / (ga.lrp_revenue + pr.lrp_revenue) *
       100::numeric                                                                                     AS total_lrp_percentage
FROM vw_aggregate_by_plan_type ga
         JOIN vw_aggregate_by_plan_type pr ON ga.event_id = pr.event_id AND ga.category_id = 1 AND pr.category_id = 3
ORDER BY ga.event_id;

alter table vw_aggregate_by_event
    owner to livgolfdb;

create view vw_sales_by_sessions
            (event_id, event_name, category_id, category, session_name, is_addon, tickets_sold, is_invite,
             total_gross_revenue, total_gross_revenue_usd, surcharge, discount)
as
SELECT e.event_id,
       e.event_name,
       tc.category_id,
       tc.category,
       s.session_name,
       CASE
           WHEN s.is_addon = true THEN 1
           ELSE 0
           END                                                                                            AS is_addon,
       sum(COALESCE(get_session_days(s.session_name, s.start_date_utc, s.end_date_utc), 1) *
           ft.quantity)                                                                                   AS tickets_sold,
       CASE
           WHEN ft.is_invite = true THEN 1
           ELSE 0
           END                                                                                            AS is_invite,
       sum(ft.unitary_price * ft.quantity::double precision)                                              AS total_gross_revenue,
       sum(ft.unitary_price * ft.quantity::double precision *
           er.rate::double precision)                                                                     AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                                  AS surcharge,
       sum(ft.discount)                                                                                   AS discount
FROM fever_sessions s
         JOIN fever_tickets ft ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON ft.purchase_id = fp.id
         LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = false
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, s.session_name, tc.category_id, tc.category, s.is_addon, ft.is_invite;

alter table vw_sales_by_sessions
    owner to livgolfdb;

create view vw_sales_by_day
            (event_id, event_name, category_id, category, session_name, is_addon, sale_day, is_invite, tickets_sold,
             total_gross_revenue, total_gross_revenue_usd, surcharge, discount)
as
SELECT e.event_id,
       e.event_name,
       tc.category_id,
       tc.category,
       s.session_name,
       CASE
           WHEN s.is_addon = true THEN 1
           ELSE 0
           END                                                                           AS is_addon,
       gd.sale_day,
       CASE
           WHEN ft.is_invite = true THEN 1
           ELSE 0
           END                                                                           AS is_invite,
       sum(ft.quantity)                                                                  AS tickets_sold,
       sum(ft.unitary_price * ft.quantity::double precision)                             AS total_gross_revenue,
       sum(ft.unitary_price * ft.quantity::double precision * er.rate::double precision) AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                 AS surcharge,
       sum(ft.discount)                                                                  AS discount
FROM fever_sessions s
         JOIN fever_tickets ft ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
         LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
         JOIN LATERAL ( SELECT generate_series(s.start_date_utc::date::timestamp with time zone,
                                               s.end_date_utc::date::timestamp with time zone,
                                               '1 day'::interval)::date AS sale_day) gd ON true
WHERE ft.status <> 'CANCELLED'::text
  AND s.session_name !~~* '%wait%'::text
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, tc.category_id, tc.category, s.session_name, gd.sale_day,
         (
             CASE
                 WHEN s.is_addon = true THEN 1
                 ELSE 0
                 END),
         (
             CASE
                 WHEN ft.is_invite = true THEN 1
                 ELSE 0
                 END)
ORDER BY e.event_id, s.session_name, gd.sale_day;

alter table vw_sales_by_day
    owner to livgolfdb;

create view test_vw_test_purchases
            (id, created_date_utc, updated_date_utc, last_ticket_cancelled_date_utc, last_ticket_transferred_date_utc,
             surcharge, currency, purchase_channel, payment_method, billing_zip_code, purchase_location_sources, coupon,
             buyer_id, buyer_email, buyer_first_name, buyer_last_name, buyer_date_of_birth, buyer_language,
             buyer_marketing_preference, utm_campaign, utm_content, utm_medium, utm_source, utm_term,
             utm_referring_domain, pl_city_name, pl_country_code, pl_region_code, pl_postal_code, pl_quality, sync_date)
as
WITH ranked AS (SELECT t.id,
                       t.created_date_utc,
                       t.updated_date_utc,
                       t.last_ticket_cancelled_date_utc,
                       t.last_ticket_transferred_date_utc,
                       t.surcharge,
                       t.currency,
                       t.purchase_channel,
                       t.payment_method,
                       t.billing_zip_code,
                       t.purchase_location_sources,
                       t.coupon,
                       t.buyer_id,
                       t.buyer_email,
                       t.buyer_first_name,
                       t.buyer_last_name,
                       t.buyer_date_of_birth,
                       t.buyer_language,
                       t.buyer_marketing_preference,
                       t.utm_campaign,
                       t.utm_content,
                       t.utm_medium,
                       t.utm_source,
                       t.utm_term,
                       t.utm_referring_domain,
                       t.pl_city_name,
                       t.pl_country_code,
                       t.pl_region_code,
                       t.pl_postal_code,
                       t.pl_quality,
                       t.sync_date,
                       CASE
                           WHEN t.pl_quality = 'HIGH'::text THEN 3
                           WHEN t.pl_quality = 'MEDIUM'::text THEN 2
                           WHEN t.pl_quality = 'LOW'::text THEN 1
                           ELSE 0
                           END                                                       AS quality_priority,
                       row_number() OVER (PARTITION BY t.id ORDER BY (
                           CASE
                               WHEN t.pl_quality = 'HIGH'::text THEN 3
                               WHEN t.pl_quality = 'MEDIUM'::text THEN 2
                               WHEN t.pl_quality = 'LOW'::text THEN 1
                               ELSE 0
                               END) DESC, t.updated_date_utc DESC, t.sync_date DESC) AS rn
                FROM test_purchases_history t)
SELECT id,
       created_date_utc,
       updated_date_utc,
       last_ticket_cancelled_date_utc,
       last_ticket_transferred_date_utc,
       surcharge,
       currency,
       purchase_channel,
       payment_method,
       billing_zip_code,
       purchase_location_sources,
       coupon,
       buyer_id,
       buyer_email,
       buyer_first_name,
       buyer_last_name,
       buyer_date_of_birth,
       buyer_language,
       buyer_marketing_preference,
       utm_campaign,
       utm_content,
       utm_medium,
       utm_source,
       utm_term,
       utm_referring_domain,
       pl_city_name,
       pl_country_code,
       pl_region_code,
       pl_postal_code,
       pl_quality,
       sync_date
FROM ranked
WHERE rn = 1;

alter table test_vw_test_purchases
    owner to livgolfdb;

create view test_vw_test_purchases_delete
            (id, created_date_utc, updated_date_utc, last_ticket_cancelled_date_utc, last_ticket_transferred_date_utc,
             surcharge, currency, purchase_channel, payment_method, billing_zip_code, purchase_location_sources, coupon,
             buyer_id, buyer_email, buyer_first_name, buyer_last_name, buyer_date_of_birth, buyer_language,
             buyer_marketing_preference, utm_campaign, utm_content, utm_medium, utm_source, utm_term,
             utm_referring_domain, pl_city_name, pl_country_code, pl_region_code, pl_postal_code, pl_quality)
as
WITH ranked AS (SELECT t.id,
                       t.created_date_utc,
                       t.updated_date_utc,
                       t.last_ticket_cancelled_date_utc,
                       t.last_ticket_transferred_date_utc,
                       t.surcharge,
                       t.currency,
                       t.purchase_channel,
                       t.payment_method,
                       t.billing_zip_code,
                       t.purchase_location_sources,
                       t.coupon,
                       t.buyer_id,
                       t.buyer_email,
                       t.buyer_first_name,
                       t.buyer_last_name,
                       t.buyer_date_of_birth,
                       t.buyer_language,
                       t.buyer_marketing_preference,
                       t.utm_campaign,
                       t.utm_content,
                       t.utm_medium,
                       t.utm_source,
                       t.utm_term,
                       t.utm_referring_domain,
                       t.pl_city_name,
                       t.pl_country_code,
                       t.pl_region_code,
                       t.pl_postal_code,
                       t.pl_quality,
                       CASE
                           WHEN t.pl_quality = 'HIGH'::text THEN 3
                           WHEN t.pl_quality = 'MEDIUM'::text THEN 2
                           WHEN t.pl_quality = 'LOW'::text THEN 1
                           ELSE 0
                           END                                     AS quality_priority,
                       row_number() OVER (PARTITION BY t.id ORDER BY (
                           CASE
                               WHEN t.pl_quality = 'HIGH'::text THEN 3
                               WHEN t.pl_quality = 'MEDIUM'::text THEN 2
                               WHEN t.pl_quality = 'LOW'::text THEN 1
                               ELSE 0
                               END) DESC, t.updated_date_utc DESC) AS rn
                FROM test_purchases_history t)
SELECT id,
       created_date_utc,
       updated_date_utc,
       last_ticket_cancelled_date_utc,
       last_ticket_transferred_date_utc,
       surcharge,
       currency,
       purchase_channel,
       payment_method,
       billing_zip_code,
       purchase_location_sources,
       coupon,
       buyer_id,
       buyer_email,
       buyer_first_name,
       buyer_last_name,
       buyer_date_of_birth,
       buyer_language,
       buyer_marketing_preference,
       utm_campaign,
       utm_content,
       utm_medium,
       utm_source,
       utm_term,
       utm_referring_domain,
       pl_city_name,
       pl_country_code,
       pl_region_code,
       pl_postal_code,
       pl_quality
FROM ranked
WHERE rn = 1;

alter table test_vw_test_purchases_delete
    owner to livgolfdb;

create view vw_invalid_session_days (event_id, event_name, session_id, session_name, start_date_utc, end_date_utc) as
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       s.start_date_utc,
       s.end_date_utc
FROM fever_sessions s
         JOIN fever_tickets t ON t.session_id = s.session_id
         JOIN fever_plans p ON t.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
WHERE s.is_wait_list IS FALSE
  AND get_session_days(s.session_name, s.start_date_utc, s.end_date_utc) IS NULL
ORDER BY e.event_id, s.session_name;

alter table vw_invalid_session_days
    owner to livgolfdb;

create view vw_sales_by_event_day
            (event_id, event_name, session_id, session_name, session_day, is_addon, is_invite, category_id, category,
             tickets_sold, total_gross_revenue, total_gross_revenue_usd, total_surcharge, total_discount)
as
WITH session_days AS (SELECT s_1.session_id,
                             s_1.session_name,
                             s_1.is_addon,
                             s_1.is_wait_list,
                             COALESCE(get_session_days(s_1.session_name, s_1.start_date_utc, s_1.end_date_utc),
                                      1)                              AS session_days,
                             generate_series(s_1.start_date_utc, s_1.start_date_utc + (COALESCE(get_session_days(
                                                                                                        s_1.session_name,
                                                                                                        s_1.start_date_utc,
                                                                                                        s_1.end_date_utc),
                                                                                                1) -
                                                                                       1)::double precision *
                                                                                      '1 day'::interval,
                                             '1 day'::interval)::date AS session_day
                      FROM fever_sessions s_1)
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       sd.session_day,
       CASE
           WHEN s.is_addon = true THEN 1
           ELSE 0
           END                                                                                   AS is_addon,
       CASE
           WHEN ft.is_invite = true THEN 1
           ELSE 0
           END                                                                                   AS is_invite,
       tc.category_id,
       tc.category,
       sum(ft.quantity)                                                                          AS tickets_sold,
       sum(ft.unitary_price / sd.session_days::double precision * ft.quantity::double precision) AS total_gross_revenue,
       sum(ft.unitary_price / sd.session_days::double precision * ft.quantity::double precision /
           er.rate::double precision)                                                            AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                         AS total_surcharge,
       sum(ft.discount)                                                                          AS total_discount
FROM fever_tickets ft
         JOIN fever_sessions s ON ft.session_id = s.session_id
         JOIN session_days sd ON sd.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         JOIN fever_purchases fp ON fp.id = ft.purchase_id
         JOIN exchange_rate er ON er.currency::text = fp.currency
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = false
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, s.session_id, s.session_name, sd.session_day, tc.category_id, tc.category,
         s.is_addon, ft.is_invite
ORDER BY e.event_id, s.session_name, sd.session_day;

alter table vw_sales_by_event_day
    owner to livgolfdb;

create view vw_sales_by_geographics
            (event_id, event_name, session_id, session_name, category_id, category_name, payment_method, pl_country,
             pl_city, tickets_sold, number_of_orders, total_gross_revenue, total_gross_revenue_usd, surcharge, discount)
as
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       tc.category_id,
       tc.category                                                                                        AS category_name,
       opld.payment_method,
       COALESCE(opld.country, 'Unknown'::character varying)                                               AS pl_country,
       COALESCE(opld.city, '-'::character varying)                                                        AS pl_city,
       sum(COALESCE(get_session_days(s.session_name, s.start_date_utc, s.end_date_utc), 1) *
           ft.quantity)                                                                                   AS tickets_sold,
       count(DISTINCT ft.purchase_id)                                                                     AS number_of_orders,
       sum(ft.unitary_price * ft.quantity::double precision)                                              AS total_gross_revenue,
       sum(ft.unitary_price * ft.quantity::double precision *
           er.rate::double precision)                                                                     AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                                  AS surcharge,
       sum(ft.discount)                                                                                   AS discount
FROM fever_tickets ft
         JOIN fever_sessions s ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
         LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
         LEFT JOIN order_purchase_location_dump opld ON opld.order_id = p.purchase_id AND opld.plan_id = p.plan_id AND
                                                        opld.session_label::text = s.session_name
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = false
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, s.session_id, s.session_name, tc.category_id, tc.category, opld.payment_method,
         opld.country, opld.city;

alter table vw_sales_by_geographics
    owner to livgolfdb;

create view vw_sales_by_demographics
            (event_id, event_name, session_id, session_name, category_id, category_name, payment_method, buyer_age,
             pl_country, pl_region_code, pl_city, tickets_sold, total_gross_revenue, total_gross_revenue_usd, surcharge,
             discount, purchase_count)
as
WITH purchase_location_from_dump AS (SELECT DISTINCT ON (opl.order_id, opl.plan_id) opl.order_id AS purchase_id,
                                                                                    opl.plan_id,
                                                                                    opl.country  AS country_name,
                                                                                    NULL::text   AS region_code,
                                                                                    opl.city
                                     FROM order_purchase_location_dump opl
                                     ORDER BY opl.order_id, opl.plan_id, opl.session_label)
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       tc.category_id,
       tc.category                                                                                        AS category_name,
       fp.payment_method,
       CASE
           WHEN fp.buyer_date_of_birth IS NOT NULL THEN date_part('year'::text,
                                                                  age(fp.buyer_date_of_birth::timestamp with time zone))
           ELSE NULL::double precision
           END                                                                                            AS buyer_age,
       COALESCE(plo.country_name, c.country_name)                                                         AS pl_country,
       COALESCE(plo.region_code,
                CASE
                    WHEN fp.purchase_location_sources IS NOT NULL AND
                         (TRIM(BOTH FROM fp.purchase_location_sources) <> ALL
                          (ARRAY ['None'::text, ''::text, '[]'::text, '""'::text, 'null'::text])) THEN (regexp_match(
                            fp.purchase_location_sources, 'region_code[''"\s:]+([^''"",}]+)'::text))[1]
                    ELSE NULL::text
                    END)                                                                                  AS pl_region_code,
       COALESCE(plo.city,
                CASE
                    WHEN fp.purchase_location_sources IS NOT NULL AND
                         (TRIM(BOTH FROM fp.purchase_location_sources) <> ALL
                          (ARRAY ['None'::text, ''::text, '[]'::text, '""'::text, 'null'::text])) THEN TRIM(BOTH FROM
                                                                                                            (regexp_match(
                                                                                                                    fp.purchase_location_sources,
                                                                                                                    'city_name[''"\s:]+([^''"",}]+)'::text))[1])
                    ELSE NULL::text
                    END::character varying)                                                               AS pl_city,
       sum(COALESCE(get_session_days(s.session_name, s.start_date_utc, s.end_date_utc), 1) *
           ft.quantity)                                                                                   AS tickets_sold,
       sum(ft.unitary_price * ft.quantity::double precision)                                              AS total_gross_revenue,
       sum(ft.unitary_price * ft.quantity::double precision *
           er.rate::double precision)                                                                     AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                                  AS surcharge,
       sum(ft.discount)                                                                                   AS discount,
       count(DISTINCT fp.id)                                                                              AS purchase_count
FROM fever_tickets ft
         JOIN fever_sessions s ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
         LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
         LEFT JOIN purchase_location_from_dump plo ON fp.id = plo.purchase_id AND p.plan_id = plo.plan_id
         LEFT JOIN countries c ON c.country_code::text = (regexp_match(fp.purchase_location_sources,
                                                                       'country_code[''"\s:]+([A-Z]{2})'::text))[1] AND
                                  fp.purchase_location_sources IS NOT NULL AND
                                  (TRIM(BOTH FROM fp.purchase_location_sources) <> ALL
                                   (ARRAY ['None'::text, ''::text, '[]'::text, '""'::text, 'null'::text]))
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = false
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, s.session_id, s.session_name, tc.category_id, tc.category, fp.payment_method,
         fp.buyer_date_of_birth, fp.purchase_location_sources, plo.country_name, plo.region_code, plo.city,
         c.country_name;

alter table vw_sales_by_demographics
    owner to livgolfdb;

create view vw_fever_three_day_expand_ns
            (rn, plan_name, venue_name, session_start_date_utc, venue_timezone, event_start_date_local,
             event_start_datetime_local, event_code_final, series_start_date_local, series_end_date_local,
             session_start_datetime_est)
as
WITH venue_all_a AS (SELECT p.plan_name,
                            main.venue_name,
                            main.session_start_date_utc,
                            main.venue_timezone,
                            main.created_date_utc,
                            row_number()
                            OVER (PARTITION BY p.plan_name, (main.session_start_date_utc::date) ORDER BY main.created_date_utc DESC) AS venue_rn
                     FROM fever_tickets main
                              LEFT JOIN fever_plans p ON main.purchase_id = p.purchase_id
                     WHERE p.plan_name ~~ '%Hospitality%'::text
                        OR p.plan_name ~~ '%Grounds%'::text
                        OR p.plan_name ~~ '%Concert%'::text
                        OR p.plan_name ~~ '%General Adm%'::text
                        OR p.plan_name ~~ '%Ticket%'::text),
     venue_all_b AS (SELECT venue_all_a.plan_name,
                            venue_all_a.venue_name,
                            venue_all_a.session_start_date_utc::timestamp without time zone AS session_start_date_utc,
                            venue_all_a.venue_timezone,
                            venue_all_a.created_date_utc::timestamp without time zone       AS created_date_utc
                     FROM venue_all_a
                     WHERE venue_all_a.venue_rn = 1),
     distinct_date_counts AS (SELECT venue_all_b.plan_name,
                                     count(DISTINCT venue_all_b.session_start_date_utc) AS distinct_rn
                              FROM venue_all_b
                              GROUP BY venue_all_b.plan_name),
     venue_all AS (SELECT ddc.distinct_rn AS rn,
                          vab.plan_name,
                          vab.venue_name,
                          vab.session_start_date_utc,
                          vab.venue_timezone,
                          vab.created_date_utc
                   FROM venue_all_b vab
                            JOIN distinct_date_counts ddc ON vab.plan_name = ddc.plan_name),
     venue_1 AS (SELECT venue_all.rn,
                        venue_all.plan_name,
                        venue_all.venue_name,
                        venue_all.session_start_date_utc,
                        venue_all.venue_timezone
                 FROM venue_all
                 WHERE venue_all.rn = 1),
     venue_2 AS (SELECT venue_all.rn,
                        venue_all.plan_name,
                        venue_all.venue_name,
                        venue_all.session_start_date_utc + '1 day'::interval AS session_start_date_utc,
                        venue_all.venue_timezone
                 FROM venue_all
                 WHERE venue_all.rn = 1),
     venue_3 AS (SELECT venue_all.rn,
                        venue_all.plan_name,
                        venue_all.venue_name,
                        venue_all.session_start_date_utc + '2 days'::interval AS session_start_date_utc,
                        venue_all.venue_timezone
                 FROM venue_all
                 WHERE venue_all.rn = 1),
     venue_4 AS (SELECT venue_all.rn,
                        venue_all.plan_name,
                        venue_all.venue_name,
                        venue_all.session_start_date_utc + '3 days'::interval AS session_start_date_utc,
                        venue_all.venue_timezone
                 FROM venue_all
                 WHERE venue_all.rn = 1),
     venue_exp AS (SELECT venue_all.rn,
                          venue_all.plan_name,
                          venue_all.venue_name,
                          venue_all.session_start_date_utc,
                          venue_all.venue_timezone
                   FROM venue_all
                   WHERE venue_all.rn <> 1),
     venue_comb AS (SELECT venue_1.rn,
                           venue_1.plan_name,
                           venue_1.venue_name,
                           venue_1.session_start_date_utc,
                           venue_1.venue_timezone
                    FROM venue_1
                    UNION ALL
                    SELECT venue_2.rn,
                           venue_2.plan_name,
                           venue_2.venue_name,
                           venue_2.session_start_date_utc,
                           venue_2.venue_timezone
                    FROM venue_2
                    UNION ALL
                    SELECT venue_3.rn,
                           venue_3.plan_name,
                           venue_3.venue_name,
                           venue_3.session_start_date_utc,
                           venue_3.venue_timezone
                    FROM venue_3
                    UNION ALL
                    SELECT venue_exp.rn,
                           venue_exp.plan_name,
                           venue_exp.venue_name,
                           venue_exp.session_start_date_utc,
                           venue_exp.venue_timezone
                    FROM venue_exp),
     venue_comb_local AS (SELECT v_1.rn,
                                 v_1.plan_name,
                                 v_1.venue_name,
                                 v_1.session_start_date_utc,
                                 v_1.venue_timezone,
                                 ((v_1.session_start_date_utc AT TIME ZONE 'UTC'::text) AT TIME ZONE
                                  v_1.venue_timezone)       AS session_start_datetime_local,
                                 ((v_1.session_start_date_utc AT TIME ZONE 'UTC'::text) AT TIME ZONE
                                  'America/New_York'::text) AS session_start_datetime_est
                          FROM venue_comb v_1)
SELECT count(session_start_datetime_local) OVER (PARTITION BY plan_name) AS rn,
       plan_name,
       venue_name,
       session_start_date_utc,
       venue_timezone,
       session_start_datetime_local::date                                AS event_start_date_local,
       session_start_datetime_local                                      AS event_start_datetime_local,
       upper(to_char(session_start_datetime_local, 'Dy'::text))          AS event_code_final,
       min(session_start_datetime_local) OVER (PARTITION BY plan_name)   AS series_start_date_local,
       max(session_start_datetime_local) OVER (PARTITION BY plan_name)   AS series_end_date_local,
       session_start_datetime_est
FROM venue_comb_local v
ORDER BY plan_name;

alter table vw_fever_three_day_expand_ns
    owner to livgolfdb;

create view vw_fever_series_start_and_end_date_ns(plan_name, series_start_date_local, series_end_date_local, venue_name) as
SELECT DISTINCT plan_name,
                min(
                CASE
                    WHEN series_start_date_local < '2030-01-01 00:00:00'::timestamp without time zone
                        THEN series_start_date_local
                    ELSE NULL::timestamp without time zone
                    END) OVER (PARTITION BY venue_name) AS series_start_date_local,
                max(
                CASE
                    WHEN series_end_date_local < '2030-01-01 00:00:00'::timestamp without time zone
                        THEN series_end_date_local
                    ELSE NULL::timestamp without time zone
                    END) OVER (PARTITION BY venue_name) AS series_end_date_local,
                venue_name
FROM vw_fever_three_day_expand_ns;

alter table vw_fever_series_start_and_end_date_ns
    owner to livgolfdb;

create view vw_tickets_sold_dataset_ns
            (purchase_id, ticket_id, status, calc_seat_status_ns, quantity, validated_quantity, unitary_price,
             surcharge, discount, is_invite, ticket_created_date_utc, ticket_modified_date_utc,
             ticket_purchase_date_utc, ticket_redeemed_date_utc, ticket_cancellation_date_utc,
             ticket_cancellation_first_date_utc, cancellation_type, ticket_last_transferred_date_utc, parent_ticket_id,
             rating_comment, rating_value, booking_questions, owner_id, owner_email, owner_first_name, owner_last_name,
             owner_marketing_preference, owner_date_of_birth, owner_language, plan_codes, session_id, session_name,
             session_start_date_utc, session_available_tickets, session_is_addon, session_is_wait_list, venue_name,
             venue_city, venue_country, venue_timezone, plan_id, plan_name, launch, taxonomies, series_end_date_local,
             series_start_date_local, session_capacity, session_first_purchasable_date_utc, session_days,
             location_recentive, tax_percent, location_liv, currency, flag_url, series_code, image_liv_url, course_name,
             add_hosp_tax, currency_code, currency_description, iso_code, exchange_rate_pull_date, exchange_rate_to_usd,
             created_date_local, modified_date_local, purchase_date_local, redeemed_date_local, cancellation_date_local,
             cancellation_first_date_local, last_transferred_date_local, session_start_date_local,
             session_end_date_local, session_first_purchasable_date_local, created_date_est, modified_date_est,
             purchase_date_est, redeemed_date_est, cancellation_date_est, cancellation_first_date_est,
             last_transferred_date_est, session_start_date_est, session_end_date_est,
             session_first_purchasable_date_est, event_code, liv_unitary_price_local, liv_surcharge_local,
             liv_gross_revenue_local, liv_net_revenue_w_tax_local, liv_total_tax_percent, liv_net_revenue_local,
             liv_gross_revenue_usd, liv_net_revenue_w_tax_usd, liv_net_revenue_usd, data_as_of_utc, data_as_of_est,
             purchase_channel, payment_method, billing_zip_code, purchase_location_sources, buyer_id, utm_campaign,
             utm_content, utm_medium, utm_source, utm_term, utm_referring_domain)
as
WITH info_and_fx_rates AS (SELECT c."locationRecentive"             AS location_recentive,
                                  c."taxPercent"                    AS tax_percent,
                                  c."locationLiv"                   AS location_liv,
                                  c.currency,
                                  c.flag_url,
                                  c.series_code,
                                  c."imageLIV_url"                  AS image_liv_url,
                                  c.course_name,
                                  COALESCE(c.add_hosp_tax, 0::real) AS add_hosp_tax,
                                  fx.currency_code,
                                  fx.currency_description,
                                  fx.iso_code,
                                  fx.exchange_rate_pull_date,
                                  CASE
                                      WHEN c.currency::text = 'USD'::text THEN 1::real
                                      ELSE fx.exchange_rate_to_usd
                                      END                           AS exchange_rate_to_usd
                           FROM dim_course_and_country_info_ns c
                                    LEFT JOIN dim_fx_rates fx ON c.currency::text = fx.currency_code::text AND
                                                                 "left"(c.series_code::text, 2) =
                                                                 "right"(fx.season::text, 2)),
     data_as_of_date AS (SELECT max(ft.modified_date_utc)       AS data_as_of_utc,
                                max((ft.modified_date_utc::timestamp with time zone AT TIME ZONE
                                     'America/New_York'::text)) AS data_as_of_est
                         FROM fever_tickets ft),
     fever_plans_with_series_start_date AS (SELECT p_1.purchase_id,
                                                   p_1.plan_id,
                                                   p_1.plan_name,
                                                   p_1.launch,
                                                   p_1.taxonomies,
                                                   p_1.gallery_urls,
                                                   ssd.series_end_date_local,
                                                   ssd.series_start_date_local
                                            FROM fever_plans p_1
                                                     LEFT JOIN vw_fever_series_start_and_end_date_ns ssd
                                                               ON p_1.plan_name = ssd.plan_name),
     base_ticket_table AS (SELECT t.purchase_id,
                                  t.ticket_id,
                                  t.status,
                                  t.quantity,
                                  t.validated_quantity,
                                  t.unitary_price,
                                  t.surcharge,
                                  t.discount,
                                  t.is_invite,
                                  t.created_date_utc                                    AS ticket_created_date_utc,
                                  t.modified_date_utc                                   AS ticket_modified_date_utc,
                                  t.purchase_date_utc                                   AS ticket_purchase_date_utc,
                                  t.redeemed_date_utc                                   AS ticket_redeemed_date_utc,
                                  t.cancellation_date_utc                               AS ticket_cancellation_date_utc,
                                  t.cancellation_first_date_utc                         AS ticket_cancellation_first_date_utc,
                                  t.cancellation_type,
                                  t.last_transferred_date_utc                           AS ticket_last_transferred_date_utc,
                                  t.parent_ticket_id,
                                  t.rating_comment,
                                  t.rating_value,
                                  t.booking_questions,
                                  t.owner_id,
                                  t.owner_email,
                                  t.owner_first_name,
                                  t.owner_last_name,
                                  t.owner_marketing_preference,
                                  t.owner_date_of_birth,
                                  t.owner_language,
                                  t.plan_codes,
                                  t.session_id,
                                  t.session_name,
                                  t.venue_name,
                                  t.venue_city,
                                  t.venue_country,
                                  t.venue_timezone,
                                  p_1.plan_id,
                                  p_1.plan_name,
                                  p_1.launch,
                                  p_1.taxonomies,
                                  p_1.series_end_date_local,
                                  p_1.series_start_date_local,
                                  s.available_tickets                                   AS session_available_tickets,
                                  s.capacity                                            AS session_capacity,
                                  s.first_purchasable_date_utc                          AS session_first_purchasable_date_utc,
                                  s.is_addon                                            AS session_is_addon,
                                  s.is_wait_list                                        AS session_is_wait_list,
                                  s.session_days,
                                  s.start_date_utc                                      AS session_start_date_utc,
                                  i.location_recentive,
                                  i.tax_percent,
                                  i.location_liv,
                                  i.currency,
                                  i.flag_url,
                                  i.series_code,
                                  i.image_liv_url,
                                  i.course_name,
                                  i.add_hosp_tax,
                                  i.currency_code,
                                  i.currency_description,
                                  i.iso_code,
                                  i.exchange_rate_pull_date,
                                  i.exchange_rate_to_usd,
                                  CASE
                                      WHEN s.is_addon = true THEN 'Add On'::text
                                      WHEN s.is_wait_list = true THEN 'Waitlist'::text
                                      WHEN t.unitary_price = 0::double precision THEN 'Comp'::text
                                      ELSE 'Sold'::text
                                      END                                               AS calc_seat_status_ns,
                                  ((NULLIF(t.created_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS created_date_local,
                                  ((NULLIF(t.modified_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS modified_date_local,
                                  ((NULLIF(t.purchase_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS purchase_date_local,
                                  ((NULLIF(t.redeemed_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS redeemed_date_local,
                                  ((NULLIF(t.cancellation_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS cancellation_date_local,
                                  ((NULLIF(t.cancellation_first_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE
                                   t.venue_timezone)                                    AS cancellation_first_date_local,
                                  ((NULLIF(t.last_transferred_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS last_transferred_date_local,
                                  ((NULLIF(t.session_start_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS session_start_date_local,
                                  ((NULLIF(t.session_end_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE t.venue_timezone)         AS session_end_date_local,
                                  ((NULLIF(t.session_first_purchasable_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE
                                   t.venue_timezone)                                    AS session_first_purchasable_date_local,
                                  ((NULLIF(t.created_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS created_date_est,
                                  ((NULLIF(t.modified_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS modified_date_est,
                                  ((NULLIF(t.purchase_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS purchase_date_est,
                                  ((NULLIF(t.redeemed_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS redeemed_date_est,
                                  ((NULLIF(t.cancellation_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS cancellation_date_est,
                                  ((NULLIF(t.cancellation_first_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS cancellation_first_date_est,
                                  ((NULLIF(t.last_transferred_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS last_transferred_date_est,
                                  ((NULLIF(t.session_start_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS session_start_date_est,
                                  ((NULLIF(t.session_end_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE 'America/New_York'::text) AS session_end_date_est,
                                  ((NULLIF(t.session_first_purchasable_date_utc, 'NaT'::text)::timestamp without time zone AT TIME ZONE
                                    'UTC'::text) AT TIME ZONE
                                   'America/New_York'::text)                            AS session_first_purchasable_date_est
                           FROM fever_tickets t
                                    JOIN fever_plans_with_series_start_date p_1 ON t.purchase_id = p_1.purchase_id
                                    LEFT JOIN fever_sessions s ON t.session_id = s.session_id
                                    LEFT JOIN info_and_fx_rates i ON t.venue_name = i.course_name::text AND to_char(
                                                                                                                    t.session_start_date_utc::timestamp without time zone,
                                                                                                                    'YY'::text) =
                                                                                                            "left"(i.series_code::text, 2)
                           ORDER BY t.purchase_id DESC),
     base_table_v1 AS (SELECT bt.purchase_id,
                              bt.ticket_id,
                              bt.status,
                              bt.calc_seat_status_ns,
                              bt.quantity,
                              bt.validated_quantity,
                              bt.unitary_price,
                              bt.surcharge,
                              bt.discount,
                              bt.is_invite,
                              bt.ticket_created_date_utc,
                              bt.ticket_modified_date_utc,
                              bt.ticket_purchase_date_utc,
                              bt.ticket_redeemed_date_utc,
                              bt.ticket_cancellation_date_utc,
                              bt.ticket_cancellation_first_date_utc,
                              bt.cancellation_type,
                              bt.ticket_last_transferred_date_utc,
                              bt.parent_ticket_id,
                              bt.rating_comment,
                              bt.rating_value,
                              bt.booking_questions,
                              bt.owner_id,
                              bt.owner_email,
                              bt.owner_first_name,
                              bt.owner_last_name,
                              bt.owner_marketing_preference,
                              bt.owner_date_of_birth,
                              bt.owner_language,
                              bt.plan_codes,
                              bt.session_id,
                              bt.session_name,
                              COALESCE(ex.session_start_date_utc,
                                       bt.session_start_date_utc::date::timestamp without time zone)   AS session_start_date_utc,
                              bt.session_available_tickets,
                              bt.session_is_addon,
                              bt.session_is_wait_list,
                              bt.venue_name,
                              bt.venue_city,
                              bt.venue_country,
                              bt.venue_timezone,
                              bt.plan_id,
                              bt.plan_name,
                              bt.launch,
                              bt.taxonomies,
                              bt.series_end_date_local,
                              bt.series_start_date_local,
                              bt.session_capacity,
                              bt.session_first_purchasable_date_utc,
                              bt.session_days,
                              bt.location_recentive,
                              bt.tax_percent,
                              bt.location_liv,
                              bt.currency,
                              bt.flag_url,
                              bt.series_code,
                              bt.image_liv_url,
                              bt.course_name,
                              bt.add_hosp_tax,
                              bt.currency_code,
                              bt.currency_description,
                              bt.iso_code,
                              bt.exchange_rate_pull_date,
                              bt.exchange_rate_to_usd,
                              bt.created_date_local,
                              bt.modified_date_local,
                              bt.purchase_date_local,
                              bt.redeemed_date_local,
                              bt.cancellation_date_local,
                              bt.cancellation_first_date_local,
                              bt.last_transferred_date_local,
                              COALESCE(ex.event_start_datetime_local,
                                       bt.session_start_date_local::date::timestamp without time zone) AS session_start_date_local,
                              bt.session_end_date_local,
                              bt.session_first_purchasable_date_local,
                              bt.created_date_est,
                              bt.modified_date_est,
                              bt.purchase_date_est,
                              bt.redeemed_date_est,
                              bt.cancellation_date_est,
                              bt.cancellation_first_date_est,
                              bt.last_transferred_date_est,
                              COALESCE(ex.session_start_datetime_est,
                                       bt.session_start_date_est::date::timestamp without time zone)   AS session_start_date_est,
                              bt.session_end_date_est,
                              bt.session_first_purchasable_date_est,
                              bt.series_code::text ||
                              CASE
                                  WHEN bt.session_is_wait_list = true THEN 'WAITLIST'::text
                                  ELSE COALESCE(ex.event_code_final, upper(to_char(
                                          (bt.session_start_date_utc::timestamp with time zone AT TIME ZONE
                                           bt.venue_timezone)::timestamp with time zone, 'Dy'::text)))
                                  END                                                                  AS event_code,
                              bt.unitary_price / bt.session_days::double precision                     AS liv_unitary_price_local,
                              bt.surcharge / bt.session_days::double precision                         AS liv_surcharge_local,
                              bt.unitary_price / bt.session_days::double precision * bt.quantity::double precision +
                              bt.surcharge /
                              bt.session_days::double precision                                        AS liv_gross_revenue_local,
                              bt.unitary_price / bt.session_days::double precision * bt.quantity::double precision -
                              bt.discount                                                              AS liv_net_revenue_w_tax_local,
                              bt.tax_percent +
                              CASE
                                  WHEN lower(bt.session_name) ~~ '%ground%'::text THEN 0::real
                                  ELSE bt.add_hosp_tax
                                  END                                                                  AS liv_total_tax_percent
                       FROM base_ticket_table bt
                                LEFT JOIN vw_fever_three_day_expand_ns ex
                                          ON bt.venue_name = ex.venue_name AND bt.plan_name = ex.plan_name AND
                                             CASE
                                                 WHEN ex.rn = 3 AND ex.event_code_final = 'THU'::text THEN ''::text
                                                 ELSE ex.event_code_final
                                                 END <> 'THU'::text AND bt.session_days = 3)
SELECT bt1.purchase_id,
       bt1.ticket_id,
       bt1.status,
       bt1.calc_seat_status_ns,
       bt1.quantity,
       bt1.validated_quantity,
       bt1.unitary_price,
       bt1.surcharge,
       bt1.discount,
       bt1.is_invite,
       bt1.ticket_created_date_utc,
       bt1.ticket_modified_date_utc,
       bt1.ticket_purchase_date_utc,
       bt1.ticket_redeemed_date_utc,
       bt1.ticket_cancellation_date_utc,
       bt1.ticket_cancellation_first_date_utc,
       bt1.cancellation_type,
       bt1.ticket_last_transferred_date_utc,
       bt1.parent_ticket_id,
       bt1.rating_comment,
       bt1.rating_value,
       bt1.booking_questions,
       bt1.owner_id,
       bt1.owner_email,
       bt1.owner_first_name,
       bt1.owner_last_name,
       bt1.owner_marketing_preference,
       bt1.owner_date_of_birth,
       bt1.owner_language,
       bt1.plan_codes,
       bt1.session_id,
       bt1.session_name,
       bt1.session_start_date_utc,
       bt1.session_available_tickets,
       bt1.session_is_addon,
       bt1.session_is_wait_list,
       bt1.venue_name,
       bt1.venue_city,
       bt1.venue_country,
       bt1.venue_timezone,
       bt1.plan_id,
       bt1.plan_name,
       bt1.launch,
       bt1.taxonomies,
       bt1.series_end_date_local,
       bt1.series_start_date_local,
       bt1.session_capacity,
       bt1.session_first_purchasable_date_utc,
       bt1.session_days,
       bt1.location_recentive,
       bt1.tax_percent,
       bt1.location_liv,
       bt1.currency,
       bt1.flag_url,
       bt1.series_code,
       bt1.image_liv_url,
       bt1.course_name,
       bt1.add_hosp_tax,
       bt1.currency_code,
       bt1.currency_description,
       bt1.iso_code,
       bt1.exchange_rate_pull_date,
       bt1.exchange_rate_to_usd,
       bt1.created_date_local,
       bt1.modified_date_local,
       bt1.purchase_date_local,
       bt1.redeemed_date_local,
       bt1.cancellation_date_local,
       bt1.cancellation_first_date_local,
       bt1.last_transferred_date_local,
       bt1.session_start_date_local,
       bt1.session_end_date_local,
       bt1.session_first_purchasable_date_local,
       bt1.created_date_est,
       bt1.modified_date_est,
       bt1.purchase_date_est,
       bt1.redeemed_date_est,
       bt1.cancellation_date_est,
       bt1.cancellation_first_date_est,
       bt1.last_transferred_date_est,
       bt1.session_start_date_est,
       bt1.session_end_date_est,
       bt1.session_first_purchasable_date_est,
       bt1.event_code,
       bt1.liv_unitary_price_local,
       bt1.liv_surcharge_local,
       bt1.liv_gross_revenue_local,
       bt1.liv_net_revenue_w_tax_local,
       bt1.liv_total_tax_percent,
       bt1.liv_net_revenue_w_tax_local / (1::double precision + bt1.liv_total_tax_percent)                            AS liv_net_revenue_local,
       bt1.liv_gross_revenue_local * bt1.exchange_rate_to_usd                                                         AS liv_gross_revenue_usd,
       bt1.liv_net_revenue_w_tax_local * bt1.exchange_rate_to_usd                                                     AS liv_net_revenue_w_tax_usd,
       bt1.liv_net_revenue_w_tax_local / (1::double precision + bt1.liv_total_tax_percent) *
       bt1.exchange_rate_to_usd                                                                                       AS liv_net_revenue_usd,
       ddate.data_as_of_utc,
       ddate.data_as_of_est,
       p.purchase_channel,
       p.payment_method,
       p.billing_zip_code,
       p.purchase_location_sources,
       p.buyer_id,
       p.utm_campaign,
       p.utm_content,
       p.utm_medium,
       p.utm_source,
       p.utm_term,
       p.utm_referring_domain
FROM base_table_v1 bt1
         LEFT JOIN data_as_of_date ddate ON 1 = 1
         LEFT JOIN fever_purchases p ON bt1.purchase_id = p.id;

alter table vw_tickets_sold_dataset_ns
    owner to livgolfdb;

create function get_session_days(session_name text, start_date_utc timestamp without time zone, end_date_utc timestamp without time zone) returns integer
    immutable
    language plpgsql
as
$$
DECLARE
    day_count INTEGER;
BEGIN
    -- Try to match "N-Day" or "N Day" pattern (English with hyphen or space)
    IF session_name ~* '(\d+)[-\s]+[Dd]ay' THEN
        day_count := (regexp_match(session_name, '(\d+)[-\s]+[Dd]ay'))[1]::integer;
        RETURN day_count;
    END IF;

    -- Try to match "N-días" or "N días" pattern (Spanish with hyphen or space)
    IF session_name ~* '(\d+)[-\s]+días' THEN
        day_count := (regexp_match(session_name, '(\d+)[-\s]+días'))[1]::integer;
        RETURN day_count;
    END IF;

    -- Single day sessions (has a weekday name) - return 1
    IF session_name ~* '(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)' THEN
        RETURN 1;
    END IF;

    -- Spanish weekdays
    IF session_name ~* '(Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo)' THEN
        RETURN 1;
    END IF;

    RETURN NULL;
END;
$$;

alter function get_session_days(text, timestamp, timestamp) owner to livgolfdb;



