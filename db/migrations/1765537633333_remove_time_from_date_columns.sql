-- Migration to remove time component (00:00:00) from date columns
-- Updates session_first_purchasable_date_utc and owner_date_of_birth
-- in fever_tickets_history table

UPDATE public.fever_tickets_history
SET session_first_purchasable_date_utc = REGEXP_REPLACE(
    session_first_purchasable_date_utc,
    ' 00:00:00$',
    '',
    'g'
)
WHERE session_first_purchasable_date_utc ~ ' 00:00:00$';

UPDATE public.fever_tickets_history
SET owner_date_of_birth = REGEXP_REPLACE(
    owner_date_of_birth,
    ' 00:00:00$',
    '',
    'g'
)
WHERE owner_date_of_birth ~ ' 00:00:00$';

