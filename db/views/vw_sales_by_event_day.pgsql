CREATE OR REPLACE VIEW public.vw_sales_by_event_day AS
WITH session_days AS (
    SELECT
        s.session_id,
        s.session_name,
        s.is_addon,
        s.is_wait_list,
        s.session_days,
        generate_series(
            s.start_date_utc,
            (s.start_date_utc + (s.session_days - 1) * INTERVAL '1 day'),
            '1 day'::interval
        )::date AS session_day
    FROM fever_sessions s
)
SELECT
    e.event_id,
    e.event_name,
    s.session_id,
    s.session_name,
    sd.session_day,
    CASE
        WHEN s.is_addon = true THEN 1
        ELSE 0
    END AS is_addon,
    CASE
        WHEN ft.is_invite = true THEN 1
        ELSE 0
    END AS is_invite,
    tc.category_id,
    tc.category,
    SUM(ft.quantity) AS tickets_sold,
    SUM((ft.unitary_price / sd.session_days) * ft.quantity) AS total_gross_revenue,
    SUM(((ft.unitary_price / sd.session_days) * ft.quantity) / er.rate) AS total_gross_revenue_usd,
    SUM(ft.surcharge) AS total_surcharge,
    SUM(ft.discount) AS total_discount
FROM fever_tickets ft
    JOIN fever_sessions s ON ft.session_id = s.session_id
    JOIN session_days sd ON sd.session_id = s.session_id
    JOIN fever_plans p ON ft.purchase_id = p.purchase_id
    JOIN event_plans ep ON p.plan_id = ep.plan_id
    JOIN events e ON ep.event_id = e.event_id
    JOIN fever_purchases fp ON fp.id = ft.purchase_id
    JOIN exchange_rate er ON er.currency::text = fp.currency
    LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
WHERE
    ft.status <> 'CANCELLED'
    AND s.is_wait_list = FALSE
    AND ep.ticket_category_id IS NOT NULL
GROUP BY
    e.event_id,
    e.event_name,
    s.session_id,
    s.session_name,
    sd.session_day,
    tc.category_id,
    tc.category,
    s.is_addon,
    ft.is_invite
ORDER BY
    e.event_id,
    s.session_name,
    sd.session_day