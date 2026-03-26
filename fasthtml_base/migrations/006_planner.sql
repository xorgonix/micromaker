-- Content Planner Schema
-- Scheduled posts with revenue tracking

CREATE TABLE IF NOT EXISTS post_schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    post_date TEXT NOT NULL,  -- YYYY-MM-DD format
    post_type TEXT NOT NULL,  -- 'ppv', 'free', 'story', 'reel', 'message'
    status TEXT NOT NULL DEFAULT 'draft',  -- 'draft', 'scheduled', 'posted', 'cancelled'
    title TEXT NOT NULL,
    caption TEXT,
    notes TEXT,
    revenue_target INTEGER,  -- Target revenue in cents
    actual_revenue INTEGER,  -- Actual revenue in cents (filled after posting)
    posted_at TEXT,  -- When it was actually posted
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_post_schedule_user_date ON post_schedule(user_id, post_date);
CREATE INDEX IF NOT EXISTS idx_post_schedule_status ON post_schedule(status);
CREATE INDEX IF NOT EXISTS idx_post_schedule_type ON post_schedule(post_type);
