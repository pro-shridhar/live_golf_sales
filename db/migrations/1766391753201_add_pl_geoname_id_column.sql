ALTER TABLE fever_purchases_history
ADD COLUMN pl_geoname_id BIGINT NULL;

ALTER TABLE fever_purchases
ADD COLUMN pl_geoname_id BIGINT NULL;
