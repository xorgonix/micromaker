-- Google Calendar Integration
-- Store OAuth tokens and sync settings

CREATE TABLE IF NOT EXISTS google_calendar_auth (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    access_token TEXT,
    refresh_token TEXT,
    token_expiry TEXT,
    calendar_id TEXT,  -- The specific calendar to sync to
    sync_enabled INTEGER DEFAULT 0,  -- 0 = disabled, 1 = enabled
    last_sync_at TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_google_calendar_user ON google_calendar_auth(user_id);
