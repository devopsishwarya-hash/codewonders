-- ============================================================================
-- FILE: database/schema_sqlite.sql
-- PURPOSE:
--     Defines the relational database tables for LOCAL DEVELOPMENT using SQLite.
--
-- CONCEPTS DEMONSTRATED:
--     - Primary Key (id): Uniquely identifies every row in a table.
--     - Foreign Key (category_id): Links service_requests to categories so only
--       valid campus categories can be stored and JOIN queries work cleanly.
--     - Constraints (NOT NULL, UNIQUE, CHECK): Protect data integrity at the
--       database level.
--     - Indexes: Speed up WHERE and ORDER BY queries without scanning every row.
-- ============================================================================

-- Enable foreign key enforcement in SQLite (off by default in SQLite).
PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- TABLE 1: categories
-- Stores the official list of campus service categories.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT ''
);

-- ----------------------------------------------------------------------------
-- TABLE 2: service_requests
-- Stores every campus helpdesk ticket created by users.
-- Note for future Reserve Days (Login Enhancement):
--   A nullable `user_id` column can later be added here to link each request
--   to an authenticated user without rewriting existing data.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS service_requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    priority TEXT NOT NULL CHECK (priority IN ('Low', 'Medium', 'High', 'Critical')),
    status TEXT NOT NULL DEFAULT 'Open' CHECK (status IN ('Open', 'In Progress', 'Resolved', 'Closed')),
    requester_name TEXT NOT NULL,
    contact_information TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id) ON UPDATE CASCADE ON DELETE RESTRICT
);

-- Indexes speed up common search and filter queries
CREATE INDEX IF NOT EXISTS idx_sr_status ON service_requests(status);
CREATE INDEX IF NOT EXISTS idx_sr_priority ON service_requests(priority);
CREATE INDEX IF NOT EXISTS idx_sr_category_id ON service_requests(category_id);
CREATE INDEX IF NOT EXISTS idx_sr_created_at ON service_requests(created_at);

-- ----------------------------------------------------------------------------
-- Seed the 7 standard categories idempotently (safe to run multiple times).
-- ----------------------------------------------------------------------------
INSERT OR IGNORE INTO categories (name, description) VALUES
    ('IT Support', 'Campus Wi-Fi, software login, email, and network issues'),
    ('Computer/Laboratory', 'Lab PCs, monitors, keyboards, and lab software'),
    ('Electrical', 'Lights, fans, power sockets, UPS, and wiring issues'),
    ('Maintenance', 'Plumbing, doors, windows, furniture, and civil repairs'),
    ('Housekeeping', 'Classroom cleaning, sanitization, and waste disposal'),
    ('Classroom Equipment', 'Projectors, smart boards, microphones, and speakers'),
    ('Other', 'General campus support requests not listed above');

