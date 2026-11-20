-- CONFLUENT CLOUD TEMPLATE: not executable until MODEL_NAME and agent options
-- are replaced and a model is registered in the selected Confluent environment.
-- CREATE AGENT syntax is from Confluent's CREATE AGENT reference.
CREATE AGENT stream_trade_advisor
  USING MODEL MODEL_NAME
  USING PROMPT 'You are a DEMO-ONLY trading research analyst. Return strictly JSON with decision LONG, SHORT, or WAIT; symbol; rationale; and expiration. Do not place any orders. If context is stale or insufficient, return WAIT.'
  WITH ('max_iterations' = '1');

-- Query form verified against AI_RUN_AGENT reference; response is a ROW(status,response).
-- Never use this output directly as an order without validation.
SELECT symbol, window_end,
       AI_RUN_AGENT('stream_trade_advisor',
         CONCAT('Assess XAUUSD demo candidate. range_points=', CAST(range_points AS STRING),
                ', max_spread=', CAST(max_spread AS STRING), ', event=', event_type)) AS agent_result
FROM market_candidates
WHERE event_type = 'RANGE_EXPANSION';
