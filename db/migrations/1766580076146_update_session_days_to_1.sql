-- Migration to update session_days to 1 for event session
-- Treating this as a 1-day event for now; This will be updated in the future

UPDATE public.fever_sessions 
SET session_days = 1 
WHERE session_id = 345394648;

