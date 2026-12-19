-- Tables read mostly by sequential scan: candidates for a missing index.
SELECT
  schemaname || '.' || relname AS table_name,
  seq_scan,
  idx_scan,
  n_live_tup                   AS live_rows
FROM pg_stat_user_tables
WHERE seq_scan > coalesce(idx_scan, 0)
  AND n_live_tup > 1000
ORDER BY seq_scan DESC
LIMIT 15;

-- Indexes never used since stats were reset. They cost disk and slow writes.
-- Check with the customer before suggesting a drop: some exist for
-- uniqueness or for a monthly job.
SELECT
  s.schemaname || '.' || s.relname        AS table_name,
  s.indexrelname                          AS index_name,
  pg_size_pretty(pg_relation_size(s.indexrelid)) AS index_size,
  i.indisunique                           AS is_unique
FROM pg_stat_user_indexes s
JOIN pg_index i ON i.indexrelid = s.indexrelid
WHERE s.idx_scan = 0
ORDER BY pg_relation_size(s.indexrelid) DESC;

-- Share of reads served from memory. Below about 99% on a busy app often
-- means the working set no longer fits in RAM for the compute size.
SELECT
  round(100.0 * sum(heap_blks_hit) / nullif(sum(heap_blks_hit) + sum(heap_blks_read), 0), 2) AS table_cache_hit_pct
FROM pg_statio_user_tables;
