-- How full is the connection pool, and who is holding connections?
-- First query for "too many connections" or "remaining connection slots
-- are reserved" errors. Compare the total with max_connections.
SELECT
  (SELECT setting::int FROM pg_settings WHERE name = 'max_connections') AS max_connections,
  count(*)                                              AS total_connections,
  count(*) FILTER (WHERE state = 'active')              AS active,
  count(*) FILTER (WHERE state = 'idle')                AS idle,
  count(*) FILTER (WHERE state = 'idle in transaction') AS idle_in_transaction
FROM pg_stat_activity
WHERE backend_type = 'client backend';

-- Connections per application and user. One app holding most of the pool,
-- or many "idle in transaction" sessions, usually points at the client code.
SELECT
  coalesce(nullif(application_name, ''), '(none)') AS application,
  usename                                          AS db_user,
  state,
  count(*)                                         AS connections,
  max(now() - state_change)                        AS longest_in_state
FROM pg_stat_activity
WHERE backend_type = 'client backend'
GROUP BY 1, 2, 3
ORDER BY connections DESC;
