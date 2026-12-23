-- One row per Start; owned by exactly one user.
CREATE TABLE practice_sessions (
  id             UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id        UUID        NOT NULL REFERENCES app_user(id),
  module         TEXT        NOT NULL CHECK (module IN ('conversation', 'vocabulary', 'grammar')),
  chapter_id     UUID        REFERENCES chapters(id),  -- NULL for grammar
  is_preview     BOOLEAN     NOT NULL DEFAULT FALSE,   -- faculty testing a chapter
  realtime_model TEXT        NOT NULL,
  image_analysis JSONB,                                -- vocabulary: scene, objects, themes
  started_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  ended_at       TIMESTAMPTZ,
  end_reason     TEXT CHECK (end_reason IN ('student_ended', 'session_end_token', 'timeout', 'abandoned'))
);
CREATE INDEX practice_sessions_user_idx    ON practice_sessions (user_id, started_at DESC);
CREATE INDEX practice_sessions_chapter_idx ON practice_sessions (chapter_id);

CREATE TABLE session_turns (
  id          BIGSERIAL   PRIMARY KEY,
  session_id  UUID        NOT NULL REFERENCES practice_sessions(id) ON DELETE CASCADE,
  seq         INTEGER     NOT NULL,
  speaker     TEXT        NOT NULL CHECK (speaker IN ('student', 'tutor')),
  text        TEXT        NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE (session_id, seq)
);

CREATE TABLE corrections (
  id          BIGSERIAL   PRIMARY KEY,
  session_id  UUID        NOT NULL REFERENCES practice_sessions(id) ON DELETE CASCADE,
  turn_seq    INTEGER     NOT NULL,              -- the student turn corrected
  utterance   TEXT        NOT NULL,
  has_errors  BOOLEAN     NOT NULL,
  corrected   TEXT,
  error_stage TEXT CHECK (error_stage IN ('repeat', 'suggest_alternatives', 'give_answer')),  -- grammar only
  errors      JSONB       NOT NULL DEFAULT '[]', -- [{type, original, correction, phonetic_hint?}]
  raw         JSONB       NOT NULL,              -- full model response
  model       TEXT        NOT NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX corrections_session_idx ON corrections (session_id, turn_seq);

CREATE TABLE evaluations (
  session_id      UUID        PRIMARY KEY REFERENCES practice_sessions(id) ON DELETE CASCADE,
  report_markdown TEXT        NOT NULL,          -- strengths, weaknesses, advice
  report_data     JSONB,                         -- chart data (vocabulary word frequency, grammar errors by rule)
  model           TEXT        NOT NULL,
  created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
