CREATE OR REPLACE FUNCTION get_session_days(
    session_name TEXT,
    start_date_utc TIMESTAMP,
    end_date_utc TIMESTAMP
)
RETURNS INTEGER
LANGUAGE plpgsql
IMMUTABLE
AS $$
DECLARE
    day_count INTEGER;
BEGIN
    -- Try to match "N-Day" or "N Day" pattern (English with hyphen or space)
    IF session_name ~* '(\d+)[-\s]+[Dd]ay' THEN
        day_count := (regexp_match(session_name, '(\d+)[-\s]+[Dd]ay'))[1]::integer;
        RETURN day_count;
    END IF;
    
    -- Try to match "N-días" or "N días" pattern (Spanish with hyphen or space)
    IF session_name ~* '(\d+)[-\s]+días' THEN
        day_count := (regexp_match(session_name, '(\d+)[-\s]+días'))[1]::integer;
        RETURN day_count;
    END IF;
    
    -- Single day sessions (has a weekday name) - return 1
    IF session_name ~* '(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)' THEN
        RETURN 1;
    END IF;

    -- Spanish weekdays
    IF session_name ~* '(Lunes|Martes|Miércoles|Jueves|Viernes|Sábado|Domingo)' THEN
        RETURN 1;
    END IF;
    
    RETURN NULL;
END;
$$;

-- Example usage:
-- SELECT session_name, get_session_days(session_name, start_date_utc, end_date_utc) AS days
-- FROM fever_sessions;

