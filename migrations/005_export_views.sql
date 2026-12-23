-- Run once first: CREATE ROLE french_tutor_export LOGIN PASSWORD '...';
-- What faculty exports see: masked IDs, students only, no previews.
CREATE VIEW export_sessions AS
  SELECT s.id AS session_id, s.user_id AS student_uuid, s.module,
         c.title AS chapter_title, s.started_at, s.ended_at, s.end_reason,
         (SELECT count(*) FROM corrections k
           WHERE k.session_id = s.id AND k.has_errors) AS error_count
  FROM practice_sessions s
  JOIN app_user u ON u.id = s.user_id
  LEFT JOIN chapters c ON c.id = s.chapter_id
  WHERE u.role = 'student' AND NOT s.is_preview;

CREATE VIEW export_turns       AS SELECT t.* FROM session_turns t JOIN export_sessions e USING (session_id);
CREATE VIEW export_corrections AS SELECT k.* FROM corrections   k JOIN export_sessions e USING (session_id);
CREATE VIEW export_evaluations AS SELECT v.* FROM evaluations   v JOIN export_sessions e USING (session_id);

GRANT SELECT ON export_sessions, export_turns, export_corrections, export_evaluations
  TO french_tutor_export;
