create or replace view public.vw_aggregate_orders_by_plan as
SELECT e.event_id,
       e.event_name,
       e.start_date                                                                   AS event_start_date,
       e.venue,
       e.currency,
       a.currency_rate,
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
       COALESCE(a.total_discount, 0::numeric)::numeric(18, 2)                         AS total_discount,
       COALESCE(a.total_discount_usd, 0::numeric)::numeric(18, 2)                    AS total_discount_usd,
       a.available_tickets,
       a.total_revenue_usd / el.lrp_revenue::double precision * 100::double precision AS lrp_percentage,
       (a.ticket_sold_count * 100::numeric)::double precision /
       (a.ticket_sold_count::double precision + a.available_tickets)                  AS ticket_sold_percentage
FROM (SELECT vw_event_purchase.event_id,
             vw_event_purchase.event_name,
             vw_event_purchase.plan_id,
             vw_event_purchase.plan_name,
             vw_event_purchase.ticket_category_id,
             vw_event_purchase.currency_rate,
             sum(vw_event_purchase.quantity * vw_event_purchase.session_days) AS ticket_sold_count,
             count(*)                                                         AS order_count,
             sum(vw_event_purchase.order_revenue)                             AS total_revenue,
             sum(vw_event_purchase.order_revenue_usd)                         AS total_revenue_usd,
             sum(vw_event_purchase.discount)                                  AS total_discount,
             sum(vw_event_purchase.discount_usd)                              AS total_discount_usd,
             min(vw_event_purchase.session_available_tickets)                 AS available_tickets
      FROM vw_event_purchase
      WHERE vw_event_purchase.session_is_addon = false
      GROUP BY vw_event_purchase.event_id, vw_event_purchase.event_name, vw_event_purchase.plan_id,
               vw_event_purchase.plan_name, vw_event_purchase.ticket_category_id, vw_event_purchase.currency_rate) a
         RIGHT JOIN event_lrp el ON a.event_id = el.event_id AND a.ticket_category_id = el.category_id
         RIGHT JOIN events e ON el.event_id = e.event_id
ORDER BY e.event_id, el.category_id, a.plan_id;

