-- Confluent Cloud for Apache Flink. RUN ONLY AFTER manually creating the two Kafka topics.
-- Concrete topic names below assume an activated catalog/database in Confluent Cloud.
-- The market_ticks topic must be provisioned with schema matching this table.
CREATE TABLE IF NOT EXISTS market_ticks (
  event_id STRING,
  symbol STRING,
  bid DOUBLE,
  ask DOUBLE,
  event_time TIMESTAMP_LTZ(3),
  source STRING,
  WATERMARK FOR event_time AS event_time - INTERVAL '2' SECOND
);

CREATE TABLE IF NOT EXISTS market_candidates (
  symbol STRING,
  window_start TIMESTAMP_LTZ(3),
  window_end TIMESTAMP_LTZ(3),
  tick_count BIGINT,
  min_mid DOUBLE,
  max_mid DOUBLE,
  range_points DOUBLE,
  max_spread DOUBLE,
  event_type STRING
);
