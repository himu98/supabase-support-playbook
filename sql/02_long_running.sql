-- Queries running for more than 30 seconds, oldest first.
-- Long transactions hold locks and stop vacuum from cleaning up.
SELECT
  pid,
  usename                       AS db_user,
  state,
  now() - xact_start            AS transaction_age,
  now() - query_start           AS query_age,
  wait_event_type,
  left(query, 120)              AS query
FROM pg_stat_activity
WHERE backend_type = 'client backend'
  AND state <> 'idle'
  AND now() - query_start > interval '30 seconds'
ORDER BY query_start;

-- To stop one (only with the customer's go-ahead, it is their data):
--   SELECT pg_cancel_backend(<pid>);     -- cancels the query
--   SELECT pg_terminate_backend(<pid>);  -- closes the connection
