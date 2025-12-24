create or replace view public.vw_sales_by_demographics as
WITH purchase_location_from_dump AS (
    -- Since order_purchase_location_dump has multiple records per purchase_id (one per session_label),
    SELECT DISTINCT ON (opl.order_id, opl.plan_id)
        opl.order_id AS purchase_id,
        opl.plan_id,
        opl.country AS country_name,
        NULL AS region_code,
        opl.city
    FROM order_purchase_location_dump opl
    ORDER BY opl.order_id, opl.plan_id, opl.session_label
)
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       tc.category_id,
       tc.category                                                                       AS category_name,
       fp.payment_method,
       CASE
           WHEN fp.buyer_date_of_birth IS NOT NULL THEN date_part('year',
                                                                  age(fp.buyer_date_of_birth::timestamp with time zone))
           ELSE NULL
           END                                                                           AS buyer_age,
       COALESCE(plo.country_name, c.country_name) AS pl_country,
       COALESCE(plo.region_code, fp.pl_region_code) AS pl_region_code,
       COALESCE(plo.city, fp.pl_city_name) AS pl_city,
       sum(s.session_days * ft.quantity) AS tickets_sold,
       sum(ft.unitary_price * ft.quantity)                             AS total_gross_revenue,
       sum((ft.unitary_price * ft.quantity) / er.rate) AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                 AS surcharge,
       sum(ft.discount)                                                                  AS discount,
       count(DISTINCT fp.id)                                                                 AS purchase_count
FROM fever_tickets ft
         JOIN fever_sessions s ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
         LEFT JOIN exchange_rate er ON er.currency = fp.currency
         LEFT JOIN purchase_location_from_dump plo ON fp.id = plo.purchase_id AND p.plan_id = plo.plan_id
         LEFT JOIN countries c ON c.country_code = fp.pl_country_code
WHERE ft.status <> 'CANCELLED'
  AND s.is_wait_list = FALSE
  AND ep.ticket_category_id IS NOT NULL
GROUP BY
    e.event_id, e.event_name,
    s.session_id, s.session_name,
    tc.category_id, tc.category,
    fp.payment_method,
    fp.buyer_date_of_birth,
    fp.pl_country_code, fp.pl_region_code, fp.pl_city_name,
    plo.country_name, plo.region_code, plo.city,
    c.country_name;
