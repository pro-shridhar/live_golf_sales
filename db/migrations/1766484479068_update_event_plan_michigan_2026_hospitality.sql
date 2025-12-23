-- Migration to update event plan for Aramco LIV Golf Team Championship Michigan 2026
-- Updates plan_id and plan_name for Hospitality plan (event_id = 14, ticket_category_id = 3)

UPDATE public.event_plans 
SET plan_id = 528637, 
    plan_name = 'Aramco LIV Golf Team Championship Michigan 2026 - Hospitality Deposit' 
WHERE plan_id = 1403 
  AND plan_name = 'LIV Golf - Hospitality' 
  AND event_id = 14 
  AND ticket_category_id = 3;
