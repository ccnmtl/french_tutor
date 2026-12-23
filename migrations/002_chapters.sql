CREATE TABLE chapters (
  id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  module        TEXT        NOT NULL CHECK (module IN ('conversation', 'vocabulary', 'grammar')),
  title         TEXT        NOT NULL,
  description   TEXT        NOT NULL DEFAULT '',
  custom_prompt TEXT        NOT NULL DEFAULT '',  -- appended to the module's system prompt
  order_index   INTEGER     NOT NULL DEFAULT 0,
  created_by    UUID        REFERENCES app_user(id),
  updated_by    UUID        REFERENCES app_user(id),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  deleted_at    TIMESTAMPTZ                       -- soft delete; sessions keep their link
);
CREATE INDEX chapters_module_order_idx
  ON chapters (module, order_index) WHERE deleted_at IS NULL;

CREATE TABLE chapter_materials (
  id            UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
  chapter_id    UUID        NOT NULL REFERENCES chapters(id) ON DELETE CASCADE,
  position      INTEGER     NOT NULL DEFAULT 0,
  name          TEXT        NOT NULL,             -- original filename
  mime          TEXT        NOT NULL,
  size_bytes    INTEGER     NOT NULL,
  kind          TEXT        NOT NULL CHECK (kind IN ('text', 'image')),
  text_content  TEXT,                             -- extracted text, ≤ 15k chars
  image_data    BYTEA,                            -- compressed JPEG, ≤ 1 MB
  created_by    UUID        REFERENCES app_user(id),
  created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  CHECK ((kind = 'text'  AND text_content IS NOT NULL AND image_data IS NULL)
      OR (kind = 'image' AND image_data  IS NOT NULL AND text_content IS NULL))
);
CREATE INDEX chapter_materials_chapter_idx
  ON chapter_materials (chapter_id, position);
