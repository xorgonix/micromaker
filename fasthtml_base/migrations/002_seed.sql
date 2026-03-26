-- admin user (password will be set by app on first run if not present)
INSERT OR IGNORE INTO user (username, email, password_hash, is_admin)
VALUES ('admin', 'admin@example.com', '$2b$12$placeholderhash', 1);

-- default timeline
INSERT OR IGNORE INTO timeline (owner_user_id, slug, title, is_public, timezone)
SELECT id, 'family-world', 'Family + World Events', 1, 'UTC' FROM user WHERE username='admin';

-- event types
INSERT OR IGNORE INTO event_type (timeline_id, slug, label, color_class)
SELECT t.id, 'family', 'Family', NULL
FROM timeline t WHERE t.slug='family-world';

INSERT OR IGNORE INTO event_type (timeline_id, slug, label, color_class)
SELECT t.id, 'world', 'World', 'col2-slategray'
FROM timeline t WHERE t.slug='family-world';

-- World events
INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'ww1', et.id,
       'World War I', NULL,
       '1914-07-28', '1918-11-11', 'd-tape-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'ruhleben', et.id,
       'Ruhleben internment camp (Roy)', NULL,
       '1914-11-01', '1918-11-11', 'd-tape-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'ww2', et.id,
       'World War II', NULL,
       '1939-09-01', '1945-09-02', 'd-tape-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'pearl', et.id,
       'Pearl Harbor (stepfather present)', NULL,
       '1941-12-07', NULL, 'd-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'danish-lib', et.id,
       'Liberation of Denmark', NULL,
       '1945-05-05', NULL, 'd-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'hamburg-cc', et.id,
       'British Control Commission — Hamburg', NULL,
       '1945-05-08', '1949-12-31', 'd-tape-event col2-slategray', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='world'
WHERE tl.slug='family-world';

-- Family events
INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'maler-roots', et.id,
       'Maler family in S. Germany/Alsace (≈1880–1920)', NULL,
       '1880-01-01', '1920-12-31', 'd-tape-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'roy-born', et.id,
       'Roy Smith born (≈1895)', NULL,
       '1895-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'mom-born', et.id,
       'Mother born (1929) — Roy + 1st wife (née Maler)', NULL,
       '1929-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'dad-born', et.id,
       'Father born (1924), near Horsens, Denmark', NULL,
       '1924-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'roy-leaves-w1', et.id,
       'Roy separates from Wife #1 as WWII begins', NULL,
       '1939-09-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'resistance', et.id,
       'Danish Resistance (Hvidsten link)', NULL,
       '1941-01-01', '1945-05-05', 'd-tape-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'hamburg-balls', et.id, 'Hamburg: Roy in British Control Commission ballroom weekly balls', 'Roy hosted weekly balls in requisitioned house.', '1946-01-01', '1949-12-31', 'd-tape-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug = 'family'
WHERE tl.slug = 'family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'parents-meet', et.id,
       'At a Hamburg ball: father meets mother', NULL,
       '1946-06-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'marriage-1953', et.id,
       'Parents marry (1953)', NULL,
       '1953-06-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'you-born', et.id,
       'You are born (1959)', NULL,
       '1959-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'roy-wife2', et.id,
       'Roy''s Wife #2 (Hamburg era)', NULL,
       '1947-01-01', '1950-12-31', 'd-tape-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'roy-wife3', et.id,
       'Roy''s Wife #3 (throat-cancer recovery)', NULL,
       '1951-01-01', '1973-01-01', 'd-tape-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'roy-age78', et.id,
       'At 78, Roy leaves Wife #3 for 36-year-old partner', NULL,
       '1973-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'father-dies', et.id,
       'Father dies (1974)', NULL,
       '1974-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'pilot-born', et.id,
       'Stepfather born (1924), son of Pearl Harbor base commander', NULL,
       '1924-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'pilot-marries', et.id,
       'Mother marries Pan Am pilot (1977)', NULL,
       '1977-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'pilot-dies', et.id,
       'Pan Am pilot dies (2007)', NULL,
       '2007-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';

INSERT OR IGNORE INTO event (timeline_id, ext_id, type_id, text, details, start_date, stop_date, css_class, sort_key)
SELECT tl.id, 'mom-dies', et.id,
       'Mother dies (2023)', NULL,
       '2023-01-01', NULL, 'd-event', 0
FROM timeline tl
JOIN event_type et ON et.timeline_id = tl.id AND et.slug='family'
WHERE tl.slug='family-world';