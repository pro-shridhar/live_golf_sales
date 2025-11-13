create or replace view public.vw_event_purchase (
    event_id,
    event_name,
    currency,
    plan_id,
    plan_name,
    ticket_category_id,
    purchase_id,
    ticket_id,
    status,
    quantity,
    unitary_price,
    surcharge,
    discount,
    created_date_utc,
    purchase_date_utc,
    session_id,
    session_is_addon,
    session_is_wait_list,
    session_available_tickets,
    order_revenue,
    order_revenue_usd,
    session_name,
    session_end_date_utc,
    session_start_date_utc,
    session_days
) as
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
    t.unitary_price * t.quantity::double precision + t.surcharge AS order_revenue,
    (
        t.unitary_price * t.quantity::double precision + t.surcharge
    ) / er.rate::double precision AS order_revenue_usd,
    t.session_name,
    t.session_end_date_utc,
    t.session_start_date_utc,
    COALESCE(get_session_days(t.session_name, t.session_start_date_utc::timestamp, t.session_end_date_utc::timestamp), 1) AS session_days
FROM fever_tickets t
    JOIN fever_plans p ON t.purchase_id = p.purchase_id
    JOIN event_plans ep ON p.plan_id = ep.plan_id
    JOIN events e ON ep.event_id = e.event_id
    JOIN exchange_rate er ON e.currency::text = er.currency::text
WHERE t.status <> 'CANCELLED'::text;