-- ============================================================================
-- FILE: database/schema_tidb.sql
-- PURPOSE:
--     Defines the relational database tables for CLOUD DEPLOYMENT using
--     TiDB Cloud (MySQL-compatible SQL).
--
-- HOW TO USE THIS FILE:
--     You can run these statements in the TiDB Cloud SQL Editor, or let the
--     application run them automatically on startup when DB_BACKEND=tidb.
-- ============================================================================

-- Create the database if it does not already exist
CREATE DATABASE IF NOT EXISTS campus_helpdesk
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE campus_helpdesk;

-- ----------------------------------------------------------------------------
-- TABLE 1: categories
-- Stores the official list of campus service categories.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS categories (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255) NOT NULL DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- TABLE 2: service_requests
-- Stores every campus helpdesk ticket created by users.
-- Note for future Reserve Days (Login Enhancement):
--   A `user_id` BIGINT NULL column + FOREIGN KEY to `users(id)` can be added
--   here later without breaking existing single-user records.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS service_requests (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category_id BIGINT NOT NULL,
    priority ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL DEFAULT 'Medium',
    status ENUM('Open', 'In Progress', 'Resolved', 'Closed') NOT NULL DEFAULT 'Open',
    requester_name VARCHAR(120) NOT NULL,
    contact_information VARCHAR(150) NOT NULL DEFAULT '',
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    INDEX idx_sr_status (status),
    INDEX idx_sr_priority (priority),
    INDEX idx_sr_category_id (category_id),
    INDEX idx_sr_created_at (created_at),
    CONSTRAINT fk_service_requests_category
        FOREIGN KEY (category_id) REFERENCES categories(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ----------------------------------------------------------------------------
-- Seed the 7 standard categories idempotently (INSERT IGNORE skips duplicates).
-- ----------------------------------------------------------------------------
INSERT IGNORE INTO categories (name, description) VALUES
    ('IT Support', 'Campus Wi-Fi, software login, email, and network issues'),
    ('Computer/Laboratory', 'Lab PCs, monitors, keyboards, and lab software'),
    ('Electrical', 'Lights, fans, power sockets, UPS, and wiring issues'),
    ('Maintenance', 'Plumbing, doors, windows, furniture, and civil repairs'),
    ('Housekeeping', 'Classroom cleaning, sanitization, and waste disposal'),
    ('Classroom Equipment', 'Projectors, smart boards, microphones, and speakers'),
    ('Other', 'General campus support requests not listed above');

