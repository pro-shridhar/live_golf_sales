create or replace view public.vw_event_purchase as
SELECT e.event_id,
  e.event_name,
  e.currency,
  er.rate AS currency_rate,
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
  t.discount / er.rate::double precision AS discount_usd,
  t.session_name,
  t.session_end_date_utc,
  t.session_start_date_utc,
  fs.session_days
FROM fever_tickets t
  JOIN fever_sessions fs ON t.session_id = fs.session_id
  JOIN fever_plans p ON t.purchase_id = p.purchase_id
  JOIN event_plans ep ON p.plan_id = ep.plan_id
  JOIN events e ON ep.event_id = e.event_id
  JOIN exchange_rate er ON e.currency::text = er.currency::text
WHERE t.status <> 'CANCELLED'::text;
