CREATE INDEX IF NOT EXISTS idx_event_timeline ON event(timeline_id);
CREATE INDEX IF NOT EXISTS idx_event_type     ON event(type_id);
CREATE INDEX IF NOT EXISTS idx_event_start    ON event(start_date);
CREATE INDEX IF NOT EXISTS idx_type_timeline  ON event_type(timeline_id);