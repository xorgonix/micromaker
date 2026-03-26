PRAGMA foreign_keys = ON;

-- Earnings data from platform CSV imports
CREATE TABLE IF NOT EXISTS earnings (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id       INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  date          TEXT NOT NULL,           -- YYYY-MM-DD format
  platform      TEXT DEFAULT 'onlyfans', -- onlyfans, patreon, etc.
  
  -- Revenue breakdown (stored as integer cents)
  subs_revenue  INTEGER DEFAULT 0,       -- subscription income
  tips_revenue  INTEGER DEFAULT 0,       -- tips received
  ppv_revenue   INTEGER DEFAULT 0,       -- pay-per-view sales
  other_revenue INTEGER DEFAULT 0,       -- other income
  
  -- Counts
  new_subs      INTEGER DEFAULT 0,
  total_subs    INTEGER DEFAULT 0,
  churned_subs  INTEGER DEFAULT 0,
  
  -- Metadata
  import_date   TEXT DEFAULT (datetime('now')),
  raw_data      TEXT,                    -- JSON blob of original CSV row
  
  UNIQUE (user_id, date, platform)
);

-- Analytics summaries and cached metrics
CREATE TABLE IF NOT EXISTS metrics_cache (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id       INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
  metric_type   TEXT NOT NULL,           -- 'weekly_kpi', 'monthly_summary', etc.
  period_start  TEXT NOT NULL,           -- YYYY-MM-DD
  period_end    TEXT NOT NULL,           -- YYYY-MM-DD
  
  -- Cached values (JSON)
  data          TEXT NOT NULL,           -- JSON blob with calculated metrics
  
  calculated_at TEXT DEFAULT (datetime('now')),
  
  UNIQUE (user_id, metric_type, period_start, period_end)
);

CREATE INDEX IF NOT EXISTS idx_earnings_user_date ON earnings(user_id, date DESC);
CREATE INDEX IF NOT EXISTS idx_metrics_user_type ON metrics_cache(user_id, metric_type);
