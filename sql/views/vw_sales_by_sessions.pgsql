create view public.vw_sales_by_sessions (
  event_id,
  event_name,
  category_id,
  category,
  session_name,
  is_addon,
  tickets_sold,
  is_invite,
  total_gross_revenue,
  total_gross_revenue_usd,
  surcharge,
  discount
) as
SELECT e.event_id,
  e.event_name,
  tc.category_id,
  tc.category,
  s.session_name,
  CASE
    WHEN s.is_addon = true THEN 1
    ELSE 0
  END AS is_addon,
  sum(
    (s.end_date_utc::date - s.start_date_utc::date) * ft.quantity
  ) AS tickets_sold,
  CASE
    WHEN ft.is_invite = true THEN 1
    ELSE 0
  END AS is_invite,
  sum(ft.unitary_price * ft.quantity::double precision) AS total_gross_revenue,
  sum(
    ft.unitary_price * ft.quantity::double precision * er.rate::double precision
  ) AS total_gross_revenue_usd,
  sum(ft.surcharge) AS surcharge,
  sum(ft.discount) AS discount
FROM fever_sessions s
  JOIN fever_tickets ft ON ft.session_id = s.session_id
  JOIN fever_plans p ON ft.purchase_id = p.purchase_id
  JOIN event_plans ep ON p.plan_id = ep.plan_id
  JOIN events e ON ep.event_id = e.event_id
  LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
  LEFT JOIN fever_purchases fp ON ft.purchase_id = fp.id
  LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
WHERE ft.status <> 'CANCELLED'::text
  AND s.session_name !~~* '%wait%'::text
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id,
  e.event_name,
  s.session_name,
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
  );
