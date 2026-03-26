-- Subscription & Billing for CreatorOps SaaS
PRAGMA foreign_keys = ON;

-- Add subscription fields to user table
ALTER TABLE user ADD COLUMN subscription_plan TEXT DEFAULT 'starter';  -- 'starter', 'pro', 'enterprise'
ALTER TABLE user ADD COLUMN subscription_status TEXT DEFAULT 'active';  -- 'active', 'canceled', 'past_due', 'trialing'
ALTER TABLE user ADD COLUMN stripe_customer_id TEXT;
ALTER TABLE user ADD COLUMN stripe_subscription_id TEXT;
ALTER TABLE user ADD COLUMN subscription_ends_at TEXT;  -- When current period ends
ALTER TABLE user ADD COLUMN trial_ends_at TEXT;  -- For free trials

-- Payment history
CREATE TABLE IF NOT EXISTS payment (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES user(id) ON DELETE CASCADE,
    stripe_payment_id TEXT,
    amount INTEGER NOT NULL,  -- Cents
    currency TEXT DEFAULT 'usd',
    status TEXT NOT NULL,  -- 'succeeded', 'failed', 'pending'
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_payment_user ON payment(user_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_user_stripe_customer ON user(stripe_customer_id);
