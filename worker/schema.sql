-- lesson-factory queue. Nothing is ever deleted: failed rows stay as failed.
CREATE TABLE IF NOT EXISTS jobs (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  lang         TEXT NOT NULL,
  level        TEXT NOT NULL,
  lesson_id    TEXT NOT NULL,
  status       TEXT NOT NULL DEFAULT 'queued',   -- queued | running | done | failed
  attempts     INTEGER NOT NULL DEFAULT 0,
  worker_name  TEXT,
  lease_until  TEXT,
  error        TEXT,
  video_url    TEXT,
  duration_sec REAL,
  created_at   TEXT NOT NULL,
  updated_at   TEXT NOT NULL,
  UNIQUE (lang, level, lesson_id)
);
CREATE INDEX IF NOT EXISTS jobs_status_idx ON jobs (status, id);
CREATE INDEX IF NOT EXISTS jobs_updated_idx ON jobs (updated_at);
