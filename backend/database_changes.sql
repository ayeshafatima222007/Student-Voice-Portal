-- Migration script for existing snake_case tables
USE complaint_db;

CREATE TABLE IF NOT EXISTS complaint_categories (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  description TEXT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

ALTER TABLE users
  ADD COLUMN created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ADD COLUMN updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

ALTER TABLE complaints
  ADD COLUMN category_id INT UNSIGNED NULL AFTER user_id,
  ADD COLUMN assignee_id INT UNSIGNED NULL,
  MODIFY COLUMN status ENUM('PENDING', 'APPROVED', 'IN_REVIEW', 'RESOLVED', 'REJECTED') NOT NULL DEFAULT 'PENDING',
  ADD COLUMN created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ADD COLUMN updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  ADD CONSTRAINT fk_complaints_category FOREIGN KEY (category_id) REFERENCES complaint_categories(id),
  ADD CONSTRAINT fk_complaints_assignee FOREIGN KEY (assignee_id) REFERENCES users(id);

ALTER TABLE complaint_resolve_history
  ADD COLUMN resolution_status VARCHAR(30) NOT NULL DEFAULT 'RESOLVED',
  ADD COLUMN resolution_note TEXT NOT NULL,
  ADD COLUMN created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ADD COLUMN updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP;

-- Members 2 to 4 (December 2026): run these once on an existing database.
-- 1. Suspend and activate accounts (Member 4)
ALTER TABLE users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;

-- 2. The Approved status is gone, and an In Review complaint always has someone who took it (Member 3)
UPDATE complaints SET status = 'PENDING', assignee_id = NULL WHERE status = 'APPROVED';
UPDATE complaints SET status = 'PENDING' WHERE status = 'IN_REVIEW' AND assignee_id IS NULL;
ALTER TABLE complaints MODIFY COLUMN status ENUM('PENDING', 'IN_REVIEW', 'RESOLVED', 'REJECTED') NOT NULL DEFAULT 'PENDING';
-- complaints.assigned_role is no longer used. It can stay; nothing reads it.

-- 3. Optional: the database also refuses a second student with the same reg no.
-- This fails if two students already share a reg no, so fix those first:
-- SELECT reg_no, COUNT(*) FROM users WHERE reg_no IS NOT NULL GROUP BY reg_no HAVING COUNT(*) > 1;
-- ALTER TABLE users ADD UNIQUE (reg_no);

-- Member 5 (December 2026): the notifications table.
-- The backend makes this table by itself when it starts, so you do not need to run it.
-- It is here so you can see it, or make it by hand if you want.
CREATE TABLE IF NOT EXISTS notifications (
  id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  complaint_id INT UNSIGNED NOT NULL,
  message VARCHAR(255) NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_notifications_complaint FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE
);
