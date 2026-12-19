-- Small practice database so the triage queries return something.
-- Run it on a local or throwaway Postgres, never on a customer project.
CREATE TABLE IF NOT EXISTS bookings (
  id          bigserial PRIMARY KEY,
  customer_id int NOT NULL,
  status      text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS bookings_unused_idx ON bookings (created_at);

INSERT INTO bookings (customer_id, status, created_at)
SELECT (random() * 5000)::int,
       (ARRAY['new', 'paid', 'cancelled'])[1 + (random() * 2)::int],
       now() - (random() * interval '365 days')
FROM generate_series(1, 50000);

-- No index on customer_id, so this pattern shows up as sequential scans
-- in 06_index_health.sql and near the top of 04_slow_queries.sql.
SELECT count(*) FROM bookings WHERE customer_id = 42;
SELECT count(*) FROM bookings WHERE customer_id = 43;
SELECT count(*) FROM bookings WHERE customer_id = 44;
DELETE FROM bookings WHERE status = 'cancelled' AND random() < 0.5;
ANALYZE bookings;
