-- Find sessions where the session name doesn't match the date difference
-- This helps identify data quality issues
CREATE OR REPLACE VIEW public.vw_invalid_session_days AS
SELECT e.event_id,
  e.event_name,
  s.session_id,
  s.session_name,
  s.start_date_utc,
  s.end_date_utc
FROM fever_sessions s
  JOIN fever_tickets AS t ON t.session_id = s.session_id
  JOIN fever_plans p ON t.purchase_id = p.purchase_id
  JOIN event_plans ep ON p.plan_id = ep.plan_id
  JOIN events e ON ep.event_id = e.event_id
WHERE 
  s.is_wait_list is FALSE
  AND get_session_days(s.session_name, s.start_date_utc, s.end_date_utc) IS NULL
ORDER BY e.event_id, s.session_name;
