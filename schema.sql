-- 12/04/2026
-- schema.sql — Defines the VITA tables and shared schedule at the repository root.
-- Version: 0.1
-- @TwlxsDev

CREATE TABLE IF NOT EXISTS household (
    household_id TEXT PRIMARY KEY NOT NULL,
    zip_code TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS client (
    client_id INTEGER PRIMARY KEY,
    household_id TEXT NOT NULL REFERENCES household,
    full_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    zip_code TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS screening (
    screening_id TEXT PRIMARY KEY NOT NULL,
    client_id INTEGER REFERENCES client,
    passed INTEGER NOT NULL CHECK (passed IN (0, 1)),
    completed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    channel TEXT NOT NULL CHECK (channel IN ('client', 'partner', 'staff'))
);
CREATE TABLE IF NOT EXISTS location (
    location_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    address TEXT,
    service_day TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS time_slot (
    slot_id INTEGER PRIMARY KEY,
    location_id INTEGER NOT NULL REFERENCES location,
    start_time TEXT NOT NULL,
    end_time TEXT NOT NULL,
    capacity INTEGER NOT NULL DEFAULT 8 CHECK (capacity = 8),
    UNIQUE (location_id, start_time)
);
CREATE TABLE IF NOT EXISTS appointment (
    appointment_id INTEGER PRIMARY KEY,
    household_id TEXT NOT NULL UNIQUE REFERENCES household,
    client_id INTEGER NOT NULL REFERENCES client,
    screening_id TEXT NOT NULL REFERENCES screening,
    slot_id INTEGER NOT NULL REFERENCES time_slot,
    booked_by TEXT NOT NULL CHECK (booked_by IN ('client', 'partner', 'staff'))
);
CREATE INDEX IF NOT EXISTS appointment_slot ON appointment(slot_id);

CREATE VIEW IF NOT EXISTS block_schedule AS
SELECT s.slot_id, l.name AS site, s.start_time, s.end_time, s.capacity,
       COUNT(a.appointment_id) AS booked,
       s.capacity - COUNT(a.appointment_id) AS remaining
FROM time_slot s
JOIN location l ON l.location_id = s.location_id
LEFT JOIN appointment a ON a.slot_id = s.slot_id
GROUP BY s.slot_id;

CREATE TRIGGER IF NOT EXISTS block_capacity
BEFORE INSERT ON appointment
WHEN (SELECT remaining FROM block_schedule WHERE slot_id = NEW.slot_id) <= 0
BEGIN
    SELECT RAISE(ABORT, 'Block full');
END;
