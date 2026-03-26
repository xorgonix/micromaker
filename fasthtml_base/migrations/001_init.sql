PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS user (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  username      TEXT UNIQUE NOT NULL,
  email         TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  is_admin      INTEGER DEFAULT 0,
  date_registered TEXT DEFAULT (datetime('now')),
  date_updated   TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS timeline (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  owner_user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  slug          TEXT UNIQUE NOT NULL,
  title         TEXT NOT NULL,
  is_public     INTEGER DEFAULT 1,
  timezone      TEXT DEFAULT 'UTC',
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS event_type (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  timeline_id   INTEGER NOT NULL REFERENCES timeline(id) ON DELETE CASCADE,
  slug          TEXT NOT NULL,
  label         TEXT NOT NULL,
  color_class   TEXT DEFAULT NULL,
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now')),
  UNIQUE (timeline_id, slug)
);

CREATE TABLE IF NOT EXISTS event (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  timeline_id   INTEGER NOT NULL REFERENCES timeline(id) ON DELETE CASCADE,
  ext_id        TEXT NOT NULL,
  type_id       INTEGER NOT NULL REFERENCES event_type(id) ON DELETE RESTRICT,
  text          TEXT NOT NULL,
  details       TEXT,
  start_date    TEXT NOT NULL,      -- accepts date or datetime
  stop_date     TEXT,
  css_class     TEXT,
  sort_key      INTEGER DEFAULT 0,
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now')),
  UNIQUE (timeline_id, ext_id)
);