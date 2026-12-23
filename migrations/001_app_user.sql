-- No names or emails are stored.
CREATE TABLE app_user (
  id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  keycloak_sub  TEXT        NOT NULL UNIQUE,  -- never returned, logged or exported
  role          TEXT        NOT NULL CHECK (role IN ('faculty', 'student')),  -- snapshot at last login
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  last_login_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
