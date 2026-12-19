-- Queries that use the most database time in total.
-- Needs the pg_stat_statements extension (enabled by default on Supabase).
-- A query that is a little slow but runs 100,000 times a day often matters
-- more than one very slow query that runs once.
SELECT
  calls,
  round(total_exec_time::numeric, 1)                  AS total_ms,
  round(mean_exec_time::numeric, 2)                   AS mean_ms,
  rows,
  round((100 * total_exec_time / sum(total_exec_time) OVER ())::numeric, 1) AS pct_of_db_time,
  left(regexp_replace(query, '\s+', ' ', 'g'), 120)   AS query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 15;
