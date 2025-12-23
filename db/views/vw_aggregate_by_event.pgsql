create or replace view public.vw_aggregate_by_event as
SELECT ga.event_id,
    ga.event_name,
    ga.event_start_date,
    ga.venue,
    ga.currency,
    ga.currency_rate,
    ga.planned_capacity,
    ga.lrp_volume AS ga_lrp_volume,
    ga.lrp_revenue AS ga_lrp_revenue,
    ga.ticket_sold_count AS ga_tickets_sold,
    ga.available_tickets AS ga_tickets_available,
    ga.order_count AS ga_order_count,
    ga.total_revenue_usd AS ga_revenue_usd,
    COALESCE(ga.lrp_percentage, 0::numeric) AS ga_lrp_percentage,
    COALESCE(ga.ticket_sold_percentage::numeric, 0::numeric) AS ga_ticket_sold_percentage,
    pr.lrp_volume AS pr_lrp_volume,
    pr.lrp_revenue AS pr_lrp_revenue,
    pr.ticket_sold_count AS pr_tickets_sold,
    pr.available_tickets AS pr_tickets_available,
    pr.order_count AS pr_order_count,
    pr.total_revenue_usd AS pr_revenue_usd,
    COALESCE(pr.lrp_percentage, 0::numeric) AS pr_lrp_percentage,
    COALESCE(pr.ticket_sold_percentage::numeric, 0::numeric) AS pr_ticket_sold_percentage,
    ga.ticket_sold_count + pr.ticket_sold_count AS total_tickets_sold,
    ga.total_revenue_usd + pr.total_revenue_usd AS total_revenue_usd,
    ga.total_revenue + pr.total_revenue AS total_revenue,
    ga.lrp_revenue + pr.lrp_revenue AS total_lrp,
    (ga.total_revenue_usd + pr.total_revenue_usd) / (ga.lrp_revenue + pr.lrp_revenue) * 100::numeric AS total_lrp_percentage,
    CASE
        WHEN (ga.ticket_sold_count + pr.ticket_sold_count) > 0 THEN
            ((ga.total_revenue + pr.total_revenue) / (ga.ticket_sold_count + pr.ticket_sold_count)::numeric)::numeric(18, 2)
        ELSE 0
    END AS avg_gross_ticket_sale_price,
    CASE
        WHEN (ga.ticket_sold_count + pr.ticket_sold_count) > 0 THEN
            ((ga.total_revenue_usd + pr.total_revenue_usd) / (ga.ticket_sold_count + pr.ticket_sold_count)::numeric)::numeric(18, 2)
        ELSE 0
    END AS avg_gross_ticket_sale_price_usd,
    CASE
        WHEN (ga.ticket_sold_count + pr.ticket_sold_count) > 0 THEN
            (((ga.total_revenue + pr.total_revenue) - COALESCE(ga.total_discount, 0) - COALESCE(pr.total_discount, 0)) / (ga.ticket_sold_count + pr.ticket_sold_count)::numeric)::numeric(18, 2)
        ELSE 0
    END AS avg_ticket_sale_price,
    CASE
        WHEN (ga.ticket_sold_count + pr.ticket_sold_count) > 0 THEN
            (((ga.total_revenue_usd + pr.total_revenue_usd) - COALESCE(ga.total_discount_usd, 0) - COALESCE(pr.total_discount_usd, 0)) / (ga.ticket_sold_count + pr.ticket_sold_count)::numeric)::numeric(18, 2)
        ELSE 0
    END AS avg_ticket_sale_price_usd
FROM vw_aggregate_by_plan_type ga
    JOIN vw_aggregate_by_plan_type pr ON ga.event_id = pr.event_id
    AND ga.category_id = 1
    AND pr.category_id = 3
ORDER BY ga.event_id;
