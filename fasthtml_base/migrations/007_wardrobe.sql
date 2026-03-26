-- Wardrobe Tracker Schema
-- Track outfits/looks and their performance

CREATE TABLE IF NOT EXISTS wardrobe_item (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,  -- 'lingerie', 'casual', 'cosplay', 'athletic', 'formal', 'swimwear', 'other'
    tags TEXT,  -- Comma-separated tags like 'red,lace,bodysuit'
    color_primary TEXT,
    photo_url TEXT,  -- URL or path to photo (optional for MVP)
    notes TEXT,  -- Private notes
    
    -- Performance tracking
    times_worn INTEGER DEFAULT 0,
    total_tips INTEGER DEFAULT 0,  -- Total tips received while wearing (cents)
    total_ppv_revenue INTEGER DEFAULT 0,  -- Total PPV revenue (cents)
    avg_engagement REAL DEFAULT 0.0,  -- Average engagement score (calculated)
    last_worn_date TEXT,
    
    -- Metadata
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES user(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_wardrobe_user ON wardrobe_item(user_id);
CREATE INDEX IF NOT EXISTS idx_wardrobe_category ON wardrobe_item(category);
CREATE INDEX IF NOT EXISTS idx_wardrobe_performance ON wardrobe_item(total_tips DESC, total_ppv_revenue DESC);

-- Junction table to link wardrobe items to scheduled posts
CREATE TABLE IF NOT EXISTS post_wardrobe (
    post_id INTEGER NOT NULL,
    wardrobe_id INTEGER NOT NULL,
    PRIMARY KEY (post_id, wardrobe_id),
    FOREIGN KEY (post_id) REFERENCES post_schedule(id) ON DELETE CASCADE,
    FOREIGN KEY (wardrobe_id) REFERENCES wardrobe_item(id) ON DELETE CASCADE
);
