create or replace view public.vw_sales_by_sessions as
SELECT e.event_id,
  e.event_name,
  tc.category_id,
  tc.category,
  s.session_id,
  s.session_name,
  CASE
    WHEN s.is_addon = true THEN 1
    ELSE 0
  END AS is_addon,
  SUM(s.session_days * ft.quantity) AS tickets_sold,
  CASE
    WHEN ft.is_invite = true THEN 1
    ELSE 0
  END AS is_invite,
  sum(ft.unitary_price * ft.quantity::double precision) AS total_gross_revenue,
  sum(
    (ft.unitary_price * ft.quantity::double precision) / er.rate::double precision
  ) AS total_gross_revenue_usd,
  sum(ft.surcharge) AS surcharge,
  sum(ft.discount) AS discount,
  sum(ft.discount / er.rate::double precision) AS discount_usd,
  sum(ft.unitary_price * ft.quantity::double precision) - sum(ft.discount) AS total_revenue,
  sum((ft.unitary_price * ft.quantity::double precision) / er.rate::double precision) - sum(ft.discount / er.rate::double precision) AS total_revenue_usd,
  CASE
    WHEN SUM(s.session_days * ft.quantity) > 0 THEN
      (sum(ft.unitary_price * ft.quantity::double precision) / SUM(s.session_days * ft.quantity)::double precision)::numeric(18, 2)
    ELSE 0
  END AS avg_gross_ticket_sale_price,
  CASE
    WHEN SUM(s.session_days * ft.quantity) > 0 THEN
      (sum(ft.unitary_price * ft.quantity::double precision * er.rate::double precision) / SUM(s.session_days * ft.quantity)::double precision)::numeric(18, 2)
    ELSE 0
  END AS avg_gross_ticket_sale_price_usd,
  CASE
    WHEN SUM(s.session_days * ft.quantity) > 0 THEN
      ((sum(ft.unitary_price * ft.quantity::double precision) - sum(ft.discount)) / SUM(s.session_days * ft.quantity)::double precision)::numeric(18, 2)
    ELSE 0
  END AS avg_ticket_sale_price,
  CASE
    WHEN SUM(s.session_days * ft.quantity) > 0 THEN
      ((sum((ft.unitary_price * ft.quantity::double precision) / er.rate::double precision) - sum(ft.discount * er.rate::double precision)) / SUM(s.session_days * ft.quantity)::double precision)::numeric(18, 2)
    ELSE 0
  END AS avg_ticket_sale_price_usd,
  fp.currency AS currency,
  er.rate AS currency_rate
FROM fever_sessions s
  JOIN fever_tickets ft ON ft.session_id = s.session_id
  JOIN fever_plans p ON ft.purchase_id = p.purchase_id
  JOIN event_plans ep ON p.plan_id = ep.plan_id
  JOIN events e ON ep.event_id = e.event_id
  LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
  LEFT JOIN fever_purchases fp ON ft.purchase_id = fp.id
  LEFT JOIN exchange_rate er ON er.currency::text = fp.currency
WHERE ft.status <> 'CANCELLED'::text
  AND s.is_wait_list = FALSE
  AND ep.ticket_category_id IS NOT NULL
AND e.event_id = 11
GROUP BY
  e.event_id,
  e.event_name,
  s.session_id,
  s.session_name,
  tc.category_id,
  tc.category,
  s.is_addon,
  ft.is_invite,
  fp.currency,
  er.rate;
