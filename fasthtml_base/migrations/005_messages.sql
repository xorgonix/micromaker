PRAGMA foreign_keys = ON;

-- Fan profiles and tracking
CREATE TABLE IF NOT EXISTS fan (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id       INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  platform      TEXT DEFAULT 'onlyfans',
  platform_id   TEXT NOT NULL,           -- Fan's ID on the platform
  
  -- Fan details
  username      TEXT NOT NULL,
  display_name  TEXT,
  tier          TEXT DEFAULT 'free',     -- free, subscriber, vip
  
  -- Spending (stored as integer cents)
  total_spend   INTEGER DEFAULT 0,
  tips_total    INTEGER DEFAULT 0,
  ppv_total     INTEGER DEFAULT 0,
  
  -- Engagement
  total_messages INTEGER DEFAULT 0,
  last_message_at TEXT,
  last_purchase_at TEXT,
  
  -- Metadata
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now')),
  
  UNIQUE (user_id, platform, platform_id)
);

-- Message threads/conversations
CREATE TABLE IF NOT EXISTS message_thread (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id       INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  fan_id        INTEGER NOT NULL REFERENCES fan(id) ON DELETE CASCADE,
  
  -- Thread status
  is_archived   INTEGER DEFAULT 0,
  unread_count  INTEGER DEFAULT 0,
  last_msg_text TEXT,
  last_msg_at   TEXT,
  
  -- Metadata
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now')),
  
  UNIQUE (user_id, fan_id)
);

-- Individual messages
CREATE TABLE IF NOT EXISTS message (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  thread_id     INTEGER NOT NULL REFERENCES message_thread(id) ON DELETE CASCADE,
  
  -- Message details
  from_creator  INTEGER NOT NULL,        -- 1 = from creator, 0 = from fan
  text          TEXT NOT NULL,
  
  -- Optional template tracking
  template_id   INTEGER,                 -- NULL if not from template
  
  -- Metadata
  sent_at       TEXT DEFAULT (datetime('now'))
);

-- Message templates for quick replies
CREATE TABLE IF NOT EXISTS message_template (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id       INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  
  -- Template details
  name          TEXT NOT NULL,
  category      TEXT,                    -- 'greeting', 'upsell', 'retention', etc.
  body          TEXT NOT NULL,
  
  -- Usage tracking
  use_count     INTEGER DEFAULT 0,
  last_used_at  TEXT,
  
  -- Metadata
  date_created  TEXT DEFAULT (datetime('now')),
  date_updated  TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_fan_user ON fan(user_id);
CREATE INDEX IF NOT EXISTS idx_thread_user ON message_thread(user_id);
CREATE INDEX IF NOT EXISTS idx_thread_updated ON message_thread(date_updated DESC);
CREATE INDEX IF NOT EXISTS idx_message_thread ON message(thread_id, sent_at DESC);
CREATE INDEX IF NOT EXISTS idx_template_user ON message_template(user_id);
