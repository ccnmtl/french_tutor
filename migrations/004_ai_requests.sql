-- Per-student rate limits and cost visibility.
CREATE TABLE ai_requests (
  id            BIGSERIAL   PRIMARY KEY,
  user_id       UUID        NOT NULL REFERENCES app_user(id),
  session_id    UUID        REFERENCES practice_sessions(id) ON DELETE SET NULL,
  kind          TEXT        NOT NULL CHECK (kind IN ('realtime_token', 'correction', 'evaluation', 'image_analysis')),
  model         TEXT        NOT NULL,
  input_tokens  INTEGER,
  output_tokens INTEGER,
  ok            BOOLEAN     NOT NULL,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX ai_requests_user_time_idx ON ai_requests (user_id, created_at DESC);
