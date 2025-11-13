CREATE OR REPLACE VIEW public.vw_sales_by_event_day (
  event_id,
  event_name,
  session_id,
  session_name,
  session_day,
  is_addon,
  is_invite,
  category_id,
  category,
  tickets_sold,
  total_gross_revenue,
  total_surcharge,
  total_discount
) as WITH session_days AS (
  SELECT s_1.session_id,
    generate_series(
      s_1.start_date_utc::date::timestamp without time zone,
      (s_1.start_date_utc::date + 
        (COALESCE(get_session_days(s_1.session_name, s_1.start_date_utc, s_1.end_date_utc), 1) - 1) * INTERVAL '1 day'),
      '1 day'::interval
    )::date AS session_day
  FROM fever_sessions s_1
)
SELECT e.event_id,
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
  sum(ft.quantity) AS tickets_sold,
  sum(
    ft.unitary_price * ft.quantity::numeric::double precision
  ) AS total_gross_revenue,
  sum(ft.surcharge) AS total_surcharge,
  sum(ft.discount) AS total_discount
FROM fever_tickets ft
  JOIN fever_sessions s ON ft.session_id = s.session_id
  JOIN session_days sd ON sd.session_id = s.session_id
  JOIN fever_plans p ON ft.purchase_id = p.purchase_id
  JOIN event_plans ep ON p.plan_id = ep.plan_id
  JOIN events e ON ep.event_id = e.event_id
  LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
  LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
  LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = FALSE
  AND ep.ticket_category_id IS NOT NULL
GROUP BY 
  e.event_id,
  e.event_name,
  s.session_id,
  s.session_name,
  sd.session_day,
  (ft.purchase_date_utc::date),
  tc.category_id,
  tc.category,
  (
    CASE
      WHEN s.is_addon = true THEN 1
      ELSE 0
    END
  ),
  (
    CASE
      WHEN ft.is_invite = true THEN 1
      ELSE 0
    END
  )
ORDER BY e.event_id,
  s.session_name,
  sd.session_day,
  ft.purchase_date_utc::date;