-- Who is blocked, and by whom. Answers "my query just hangs".
SELECT
  blocked.pid                    AS blocked_pid,
  left(blocked.query, 80)        AS blocked_query,
  now() - blocked.query_start    AS waiting_for,
  blocking.pid                   AS blocking_pid,
  blocking.state                 AS blocking_state,
  left(blocking.query, 80)       AS blocking_query
FROM pg_stat_activity AS blocked
JOIN LATERAL unnest(pg_blocking_pids(blocked.pid)) AS b(pid) ON true
JOIN pg_stat_activity AS blocking ON blocking.pid = b.pid
ORDER BY waiting_for DESC;
