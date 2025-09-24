CREATE OR REPLACE VIEW vw_event_purchase AS
SELECT e.event_id, e.event_name, e.currency, ep.plan_id, ep.plan_name, ep.ticket_category_id, t.purchase_id, t.ticket_id, t.status, t.quantity, 
t.unitary_price, t.surcharge, t.discount, t.created_date_utc, t.purchase_date_utc, t.session_id, t.session_is_addon, t.session_is_wait_list, 
t.session_available_tickets, ((t.unitary_price * (t.quantity)::double precision) + t.surcharge) AS order_revenue, 
(((t.unitary_price * (t.quantity)::double precision) + t.surcharge) / (er.rate)::double precision) AS order_revenue_usd, t.session_name, 
t.session_end_date_utc, t.session_start_date_utc, ((t.session_end_date_utc)::date - (t.session_start_date_utc)::date) AS session_days 
FROM ((((fever_tickets t JOIN fever_plans p ON ((t.purchase_id = p.purchase_id))) JOIN event_plans ep ON ((p.plan_id = ep.plan_id))) JOIN events e 
ON ((ep.event_id = e.event_id))) JOIN exchange_rate er ON (((e.currency)::text = (er.currency)::text))) WHERE (t.status <> 'CANCELLED'::text);


CREATE OR REPLACE VIEW vw_aggregate_by_event AS
SELECT ga.event_id, ga.event_name, ga.event_start_date, ga.venue, ga.currency, ga.currency_rate, ga.planned_capacity, ga.lrp_volume AS ga_lrp_volume, 
ga.lrp_revenue AS ga_lrp_revenue, ga.ticket_sold_count AS ga_tickets_sold, ga.available_tickets AS ga_tickets_available, 
ga.order_count AS ga_order_count, ga.total_revenue_usd AS ga_revenue_usd, COALESCE(ga.lrp_percentage, (0)::numeric) AS ga_lrp_percentage, 
COALESCE((ga.ticket_sold_percentage)::numeric, (0)::numeric) AS ga_ticket_sold_percentage, pr.lrp_volume AS pr_lrp_volume, 
pr.lrp_revenue AS pr_lrp_revenue, pr.ticket_sold_count AS pr_tickets_sold, pr.available_tickets AS pr_tickets_available, pr.order_count AS pr_order_count, 
pr.total_revenue_usd AS pr_revenue_usd, COALESCE(pr.lrp_percentage, (0)::numeric) AS pr_lrp_percentage, 
COALESCE((pr.ticket_sold_percentage)::numeric, (0)::numeric) AS pr_ticket_sold_percentage, (ga.ticket_sold_count + pr.ticket_sold_count) AS total_tickets_sold, 
(ga.total_revenue_usd + pr.total_revenue_usd) AS total_revenue_usd, (ga.total_revenue + pr.total_revenue) AS total_revenue, 
(ga.lrp_revenue + pr.lrp_revenue) AS total_lrp, 
(((ga.total_revenue_usd + pr.total_revenue_usd) / (ga.lrp_revenue + pr.lrp_revenue)) * (100)::numeric) AS total_lrp_percentage 
FROM (vw_aggregate_by_plan_type ga JOIN vw_aggregate_by_plan_type pr ON (((ga.event_id = pr.event_id) AND (ga.category_id = 1) AND (pr.category_id = 3)))) 
ORDER BY ga.event_id;


CREATE OR REPLACE VIEW vw_aggregate_by_plan_type AS
SELECT event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume, lrp_revenue, planned_capacity, 
sum(ticket_sold_count) AS ticket_sold_count, sum(order_count) AS order_count, COALESCE(sum(total_revenue), (0)::numeric) AS total_revenue, 
COALESCE(sum(total_revenue_usd), (0)::numeric) AS total_revenue_usd, COALESCE((sum(available_tickets))::numeric, (0)::numeric) AS available_tickets, 
((sum(total_revenue_usd) / lrp_revenue) * (100)::numeric) AS lrp_percentage, 
(((sum(ticket_sold_count) * (100)::numeric))::double precision / ((sum(ticket_sold_count))::double precision + sum(available_tickets))) AS ticket_sold_percentage 
FROM vw_aggregate_orders_by_plan GROUP BY event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume, 
lrp_revenue, planned_capacity;


CREATE OR REPLACE VIEW vw_aggregate_orders_by_plan AS
SELECT e.event_id, e.event_name, e.start_date AS event_start_date, e.venue, e.currency, er.rate AS currency_rate, el.category_id, a.plan_id, a.plan_name, 
el.lrp_volume, el.lrp_revenue, COALESCE(a.ticket_sold_count, (0)::numeric) AS ticket_sold_count, COALESCE(a.order_count, (0)::bigint) AS order_count, 
e.planned_capacity, (a.total_revenue)::numeric(18,2) AS total_revenue, (a.total_revenue_usd)::numeric(18,2) AS total_revenue_usd, a.available_tickets, 
((a.total_revenue_usd / (el.lrp_revenue)::double precision) * (100)::double precision) AS lrp_percentage, 
(((a.ticket_sold_count * (100)::numeric))::double precision / ((a.ticket_sold_count)::double precision + a.available_tickets)) AS ticket_sold_percentage 
FROM (((( SELECT vw_event_purchase.event_id, vw_event_purchase.event_name, vw_event_purchase.plan_id, vw_event_purchase.plan_name, 
vw_event_purchase.ticket_category_id, sum((vw_event_purchase.quantity * vw_event_purchase.session_days)) AS ticket_sold_count, count(*) AS order_count, 
sum(vw_event_purchase.order_revenue) AS total_revenue, sum(vw_event_purchase.order_revenue_usd) AS total_revenue_usd, 
min(vw_event_purchase.session_available_tickets) AS available_tickets FROM vw_event_purchase WHERE (vw_event_purchase.session_is_addon = false) 
GROUP BY vw_event_purchase.event_id, vw_event_purchase.event_name, vw_event_purchase.plan_id, 
vw_event_purchase.plan_name, vw_event_purchase.ticket_category_id) a RIGHT JOIN event_lrp el ON (((a.event_id = el.event_id) 
AND (a.ticket_category_id = el.category_id)))) RIGHT JOIN events e ON ((el.event_id = e.event_id))) 
RIGHT JOIN exchange_rate er ON (((e.currency)::text = (er.currency)::text))) ORDER BY e.event_id, el.category_id, a.plan_id;



