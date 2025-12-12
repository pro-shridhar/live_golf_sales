-- Primary key for uniqueness and fast lookups
CREATE INDEX idx_purchases_history_id 
ON fever_purchases_history (id);

-- Composite index for dedup view (PARTITION BY id ORDER BY sync_date DESC)
-- PostgreSQL can use this for window function optimization
CREATE INDEX idx_purchases_history_id_sync_updated 
ON fever_purchases_history (id, sync_date DESC);

-- Primary key for uniqueness and fast lookups
CREATE INDEX idx_tickets_history_ticket_id 
ON fever_tickets_history (ticket_id);

-- Composite index for dedup view (PARTITION BY ticket_id ORDER BY sync_date DESC)
CREATE INDEX idx_tickets_history_ticket_sync_modified 
ON fever_tickets_history (ticket_id, sync_date DESC);

-- Foreign key to purchases for JOINs
CREATE INDEX idx_tickets_history_purchase_id 
ON fever_tickets_history (purchase_id);

-- Foreign key to purchases (most common lookup pattern)
CREATE INDEX idx_partners_history_purchase_id 
ON fever_partners_history (purchase_id);

-- Composite index for dedup view (PARTITION BY purchase_id ORDER BY sync_date DESC)
CREATE INDEX idx_partners_history_purchase_sync 
ON fever_partners_history (purchase_id, sync_date DESC);

-- Foreign key to purchases (most common lookup pattern)
CREATE INDEX idx_plans_history_purchase_id 
ON fever_plans_history (purchase_id);

-- Composite index for dedup view (PARTITION BY purchase_id ORDER BY sync_date DESC)
CREATE INDEX idx_plans_history_purchase_sync 
ON fever_plans_history (purchase_id, sync_date DESC);
