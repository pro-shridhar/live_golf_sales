create table public.etl_config_v3
(
    job_name             text not null
        primary key,
    last_run_timestamptz timestamp with time zone,
    last_batch_count     integer,
    updated_at           timestamp with time zone default now()
);

create index idx_event_plans_plan_id
    on public.event_plans (plan_id);

create index idx_event_plans_event_id
    on public.event_plans (event_id);

create table public.events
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

create table public.event_plans
(
    plan_id            bigint,
    plan_name          text,
    event_id           integer,
    ticket_category_id integer
);