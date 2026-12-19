-- Largest tables with their indexes, and dead rows waiting for vacuum.
-- Answers "why is my database size over the plan limit?"
SELECT
  schemaname || '.' || relname                           AS table_name,
  pg_size_pretty(pg_total_relation_size(relid))          AS total_size,
  pg_size_pretty(pg_relation_size(relid))                AS table_only,
  pg_size_pretty(pg_total_relation_size(relid) - pg_relation_size(relid)) AS indexes_and_toast,
  n_live_tup                                             AS live_rows,
  n_dead_tup                                             AS dead_rows,
  last_autovacuum
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC
LIMIT 15;

-- Whole database, for comparing with the plan's size limit.
SELECT pg_size_pretty(pg_database_size(current_database())) AS database_size;
