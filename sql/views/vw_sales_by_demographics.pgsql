create or replace view public.vw_sales_by_demographics as WITH purchase_locations AS (
  SELECT fp_1.id AS purchase_id,
    COALESCE(
      NULLIF(
        (
          regexp_match(
            fp_1.purchase_location_sources,
            'country_code[''"\s:]+([A-Z]{2})'
          )
        ) [1],
        '-'
      ),
      NULLIF(
        (
          regexp_match(
            fp_1.purchase_location_sources,
            'country_code[''"\s:]+([A-Z]{2})'
          )
        ) [1],
        'None'
      )
    ) AS pl_country_code,
    NULLIF(
      NULLIF(
        (
          regexp_match(
            fp_1.purchase_location_sources,
            'region_code[''"\s:]+([^''"",}]+)'
          )
        ) [1],
        'None'
      ),
      '-'
    ) AS pl_region_code,
    COALESCE(
      NULLIF(
        NULLIF(
          TRIM(
            BOTH
            FROM (
                regexp_match(
                  fp_1.purchase_location_sources,
                  'city_name[''"\s:]+([^''"",}]+)'
                )
              ) [1]
          ),
          'None'
        ),
        '-'
      ),
      '-'
    ) AS pl_city
  FROM fever_purchases fp_1
  WHERE fp_1.purchase_location_sources IS NOT NULL
    AND (
      TRIM(BOTH FROM fp_1.purchase_location_sources) <> ALL (ARRAY ['None'::text, ''::text, '[]'::text, '""'::text, 'null'::text])
    )
)
SELECT e.event_id,
       e.event_name,
       s.session_id,
       s.session_name,
       tc.category_id,
       tc.category                                                                       AS category_name,
       fp.payment_method,
       CASE
           WHEN fp.buyer_date_of_birth IS NOT NULL THEN date_part(' year ',
                                                                  age(fp.buyer_date_of_birth::timestamp with time zone))
           ELSE NULL::double precision
           END                                                                           AS buyer_age,
       ft.venue_country                                                                  AS purchase_country,
       ft.venue_city                                                                     AS purchase_city,
       ft.venue_name                                                                     AS purchase_venue,
       pl.pl_country_code,
       COALESCE(c.country_name, ' Other '::character varying)                              AS pl_country,
       pl.pl_region_code,
       COALESCE(pl.pl_city, ' - ')                                                   AS pl_city,
       sum(COALESCE(get_session_days(s.session_name, s.start_date_utc, s.end_date_utc), 1) * ft.quantity) AS tickets_sold,
       sum(ft.unitary_price * ft.quantity::double precision)                             AS total_gross_revenue,
       sum(ft.unitary_price * ft.quantity::double precision * er.rate::double precision) AS total_gross_revenue_usd,
       sum(ft.surcharge)                                                                 AS surcharge,
       sum(ft.discount)                                                                  AS discount
FROM fever_tickets ft
         JOIN fever_sessions s ON ft.session_id = s.session_id
         JOIN fever_plans p ON ft.purchase_id = p.purchase_id
         JOIN event_plans ep ON p.plan_id = ep.plan_id
         JOIN events e ON ep.event_id = e.event_id
         LEFT JOIN ticket_category tc ON tc.category_id = ep.ticket_category_id
         LEFT JOIN fever_purchases fp ON fp.id = ft.purchase_id
         LEFT JOIN exchange_rate er ON er.currency = fp.currency
         LEFT JOIN purchase_locations pl ON pl.purchase_id = fp.id
         LEFT JOIN countries c ON c.country_code = pl.pl_country_code
WHERE ft.status <> ' CANCELLED '
  AND s.is_wait_list = FALSE
  AND ep.ticket_category_id IS NOT NULL
GROUP BY e.event_id, e.event_name, s.session_id, s.session_name, tc.category_id, tc.category, fp.payment_method,
         fp.buyer_date_of_birth, ft.venue_country, ft.venue_city, ft.venue_name, c.country_name, pl.pl_country_code,
         pl.pl_region_code, pl.pl_city;