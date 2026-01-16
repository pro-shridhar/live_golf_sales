CREATE OR REPLACE VIEW vw_fever_tickets AS 
WITH ranked AS (
    SELECT t.purchase_id,
      t.ticket_id,
      t.status,
      t.quantity,
      t.validated_quantity,
      t.unitary_price,
      t.surcharge,
      t.discount,
      t.is_invite,
      t.created_date_utc,
      t.modified_date_utc,
      t.purchase_date_utc,
      t.redeemed_date_utc,
      t.cancellation_date_utc,
      t.cancellation_first_date_utc,
      t.cancellation_type,
      t.last_transferred_date_utc,
      t.parent_ticket_id,
      t.rating_comment,
      t.rating_value,
      t.booking_questions,
      t.owner_id,
      t.owner_email,
      t.owner_first_name,
      t.owner_last_name,
      t.owner_marketing_preference,
      t.owner_date_of_birth,
      t.owner_language,
      t.plan_codes,
      t.session_id,
      t.session_name,
      t.session_start_date_utc,
      t.session_end_date_utc,
      t.session_available_tickets,
      t.session_capacity,
      t.session_first_purchasable_date_utc,
      t.session_is_addon,
      t.session_is_wait_list,
      t.venue_name,
      t.venue_city,
      t.venue_country,
      t.venue_timezone,
      t.sync_date,
      row_number() OVER (
        PARTITION BY t.ticket_id
        ORDER BY t.sync_date DESC
      ) AS rn
    FROM fever_tickets_history t
  )
SELECT purchase_id,
  ticket_id,
  status,
  quantity,
  validated_quantity,
  unitary_price,
  surcharge,
  discount,
  is_invite,
  created_date_utc,
  modified_date_utc,
  purchase_date_utc,
  redeemed_date_utc,
  cancellation_date_utc,
  cancellation_first_date_utc,
  cancellation_type,
  last_transferred_date_utc,
  parent_ticket_id,
  rating_comment,
  rating_value,
  booking_questions,
  owner_id,
  owner_email,
  owner_first_name,
  owner_last_name,
  owner_marketing_preference,
  owner_date_of_birth,
  owner_language,
  plan_codes,
  session_id,
  session_name,
  session_start_date_utc,
  session_end_date_utc,
  session_available_tickets,
  session_capacity,
  session_first_purchasable_date_utc,
  session_is_addon,
  session_is_wait_list,
  venue_name,
  venue_city,
  venue_country,
  venue_timezone,
  sync_date
FROM ranked
WHERE (rn = 1);


create or REPLACE view vw_fever_plans(purchase_id, plan_id, plan_name, launch, taxonomies, gallery_urls) as
WITH ranked AS (SELECT t.purchase_id,
                       t.plan_id,
                       t.plan_name,
                       t.launch,
                       t.taxonomies,
                       t.gallery_urls,
                       t.sync_date,
                       row_number() OVER (PARTITION BY t.purchase_id ORDER BY t.sync_date DESC) AS rn
                FROM fever_plans_history t)
SELECT purchase_id,
       plan_id,
       plan_name,
       launch,
       taxonomies,
       gallery_urls,
       sync_date
FROM ranked
WHERE rn = 1;

CREATE OR REPLACE VIEW vw_fever_purchases AS
WITH ranked AS (
    SELECT
        t.id,
        t.created_date_utc,
        t.updated_date_utc,
        t.last_ticket_cancelled_date_utc,
        t.last_ticket_transferred_date_utc,
        t.surcharge,
        t.currency,
        t.purchase_channel,
        t.payment_method,
        t.billing_zip_code,
        t.purchase_location_sources,
        t.coupon,
        t.buyer_id,
        t.buyer_email,
        t.buyer_first_name,
        t.buyer_last_name,
        t.buyer_date_of_birth,
        t.buyer_language,
        t.buyer_marketing_preference,
        t.utm_campaign,
        t.utm_content,
        t.utm_medium,
        t.utm_source,
        t.utm_term,
        t.utm_referring_domain,
        t.pl_city_name,
        t.pl_country_code,
        t.pl_region_code,
        t.pl_postal_code,
        t.pl_quality,
        t.pl_geoname_id,
        t.sync_date,

        ROW_NUMBER() OVER (
            PARTITION BY t.id
            ORDER BY t.sync_date DESC
        ) AS rn
    FROM fever_purchases_history t
)
SELECT
    id,
    created_date_utc,
    updated_date_utc,
    last_ticket_cancelled_date_utc,
    last_ticket_transferred_date_utc,
    surcharge,
    currency,
    purchase_channel,
    payment_method,
    billing_zip_code,
    purchase_location_sources,
    coupon,
    buyer_id,
    buyer_email,
    buyer_first_name,
    buyer_last_name,
    buyer_date_of_birth,
    buyer_language,
    buyer_marketing_preference,
    utm_campaign,
    utm_content,
    utm_medium,
    utm_source,
    utm_term,
    utm_referring_domain,
    pl_city_name,
    pl_country_code,
    pl_region_code,
    pl_postal_code,
    pl_quality,
    pl_geoname_id,
    sync_date
FROM ranked
WHERE rn = 1;

CREATE OR REPLACE VIEW vw_fever_partners AS WITH ranked AS (
    SELECT t.purchase_id,
      t.partner_id,
      t.partner_name,
      t.sync_date,
      row_number() OVER (
        PARTITION BY t.purchase_id
        ORDER BY t.sync_date DESC
      ) AS rn
    FROM fever_partners_history t
  )
SELECT purchase_id,
  partner_id,
  partner_name,
  sync_date
FROM ranked
WHERE (rn = 1);

