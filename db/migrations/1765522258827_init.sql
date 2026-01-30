create table IF NOT EXISTS public.etl_config_v3
(
    job_name             text not null
        primary key,
    last_run_timestamptz timestamp with time zone,
    last_batch_count     integer,
    updated_at           timestamp with time zone default now()
);

create table IF NOT EXISTS public.exchange_rate
(
    currency varchar(32),
    rate     numeric(7, 2)
);

create table IF NOT EXISTS public.events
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

create table IF NOT EXISTS public.event_plans
(
    plan_id            bigint,
    plan_name          text,
    event_id           integer,
    ticket_category_id integer
);

create index IF NOT EXISTS idx_event_plans_plan_id
    on public.event_plans (plan_id);

create index IF NOT EXISTS idx_event_plans_event_id
    on public.event_plans (event_id);

create table IF NOT EXISTS public.ticket_category
(
    category_id integer,
    category    varchar(256)
);

create table IF NOT EXISTS public.fever_sessions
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
