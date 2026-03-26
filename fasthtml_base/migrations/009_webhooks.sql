-- Webhook System
-- Store webhook configurations and logs

CREATE TABLE IF NOT EXISTS webhook_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    event_type TEXT NOT NULL,  -- 'post_scheduled', 'post_due', 'earnings_import', 'message_received', 'wardrobe_worn'
    is_active INTEGER DEFAULT 1,
    secret_key TEXT,  -- Optional HMAC secret for verification
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS webhook_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    webhook_id INTEGER NOT NULL,
    event_type TEXT NOT NULL,
    payload TEXT NOT NULL,  -- JSON payload sent
    response_code INTEGER,
    response_body TEXT,
    success INTEGER DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (webhook_id) REFERENCES webhook_config(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_webhook_user ON webhook_config(user_id);
CREATE INDEX IF NOT EXISTS idx_webhook_event ON webhook_config(event_type);
CREATE INDEX IF NOT EXISTS idx_webhook_log ON webhook_log(webhook_id, created_at DESC);
