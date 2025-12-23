create or replace view public.vw_aggregate_by_plan_type as
SELECT event_id,
       event_name,
       event_start_date,
       venue,
       currency,
       currency_rate,
       category_id,
       lrp_volume,
       lrp_revenue,
       planned_capacity,
       sum(ticket_sold_count)                                              AS ticket_sold_count,
       sum(order_count)                                                    AS order_count,
       COALESCE(sum(total_revenue), 0::numeric)                            AS total_revenue,
       COALESCE(sum(total_revenue_usd), 0::numeric)                        AS total_revenue_usd,
       COALESCE(sum(total_discount), 0::numeric)                           AS total_discount,
       COALESCE(sum(total_discount_usd), 0::numeric)                       AS total_discount_usd,
       COALESCE(sum(available_tickets)::numeric, 0::numeric)               AS available_tickets,
       sum(total_revenue_usd) / lrp_revenue * 100::numeric                 AS lrp_percentage,
       (sum(ticket_sold_count) * 100::numeric)::double precision /
       (sum(ticket_sold_count)::double precision + sum(available_tickets)) AS ticket_sold_percentage
FROM vw_aggregate_orders_by_plan
GROUP BY event_id, event_name, event_start_date, venue, currency, currency_rate, category_id, lrp_volume, lrp_revenue,
         planned_capacity;
