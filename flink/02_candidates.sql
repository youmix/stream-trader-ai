-- For Confluent Cloud SQL workspace. Evaluate against tenant version before running.
-- Deterministic event candidate generation: never issues orders and never invokes a model.
INSERT INTO market_candidates
SELECT symbol, window_start, window_end, tick_count, min_mid, max_mid,
       max_mid - min_mid AS range_points, max_spread,
       CASE WHEN max_mid - min_mid >= 1.0 AND max_spread <= 0.50
            THEN 'RANGE_EXPANSION' ELSE 'NORMAL' END AS event_type
FROM (
  SELECT symbol, window_start, window_end,
         COUNT(*) AS tick_count,
         MIN((bid + ask) / 2.0) AS min_mid,
         MAX((bid + ask) / 2.0) AS max_mid,
         MAX(ask - bid) AS max_spread
  FROM TABLE(TUMBLE(TABLE market_ticks, DESCRIPTOR(event_time), INTERVAL '30' SECOND))
  WHERE symbol = 'XAUUSD' AND bid > 0 AND ask > bid
  GROUP BY symbol, window_start, window_end
);
