-- AI Chat Assistant System
PRAGMA foreign_keys = ON;

-- Chat threads/conversations
CREATE TABLE IF NOT EXISTS chat_thread (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    model_name TEXT DEFAULT 'nfw-monica-8b-64k',
    system_prompt TEXT,
    message_count INTEGER DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Individual chat messages
CREATE TABLE IF NOT EXISTS chat_message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thread_id INTEGER NOT NULL REFERENCES chat_thread(id) ON DELETE CASCADE,
    role TEXT NOT NULL,  -- 'user', 'assistant', 'system'
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Saved prompts library
CREATE TABLE IF NOT EXISTS saved_prompt (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    prompt_text TEXT NOT NULL,
    category TEXT,  -- 'business', 'content', 'personal', etc.
    use_count INTEGER DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Usage tracking for limits
CREATE TABLE IF NOT EXISTS chat_usage (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
    year_month TEXT NOT NULL,  -- Format: '2025-11'
    message_count INTEGER DEFAULT 0,
    UNIQUE(user_id, year_month)
);

CREATE INDEX IF NOT EXISTS idx_chat_thread_user ON chat_thread(user_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_chat_message_thread ON chat_message(thread_id, created_at);
CREATE INDEX IF NOT EXISTS idx_saved_prompt_user ON saved_prompt(user_id);
CREATE INDEX IF NOT EXISTS idx_chat_usage ON chat_usage(user_id, year_month);
