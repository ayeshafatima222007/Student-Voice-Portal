USE complaint_db;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE complaint_resolve_history;
TRUNCATE TABLE meetings;
TRUNCATE TABLE complaints;
TRUNCATE TABLE complaint_categories;
TRUNCATE TABLE users;
SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO users (id, role, reg_no, name) VALUES
  (1, 'ADMIN',   NULL,          'Dr. Tariq Mahmood'),
  (2, 'STAFF',   'STF-101',     'Ayesha Siddiqui'),
  (3, 'STAFF',   'STF-102',     'Bilal Ahmed'),
  (4, 'STUDENT', 'FA23-BCS-01', 'Zainab Fatima'),
  (5, 'STUDENT', 'FA23-BCS-02', 'Hamza Raza'),
  (6, 'STUDENT', 'FA23-BCS-03', 'Usman Ali');

INSERT INTO complaint_categories (id, name, description) VALUES
  (1, 'Facilities & Maintenance', 'Classrooms, labs, furniture, lighting, and plumbing'),
  (2, 'IT & Network', 'Wi-Fi, projectors, lab systems, and campus portals'),
  (3, 'Academics & Administration', 'Timetables, lab hours, and general student services');

INSERT INTO complaints (id, user_id, category_id, description, status, ref_id, is_anonymous, assigned_role, assignee_id) VALUES
  (1, 4,    2, 'Projector in Lab 3 flickers continuously during morning lectures.', 'IN_REVIEW', 'SVP-1001A1', FALSE, 'STAFF', 2),
  (2, NULL, 1, 'Washroom taps on the second floor are leaking and wasting water.',  'PENDING',   'SVP-1002B2', TRUE,  NULL,    NULL),
  (3, 5,    2, 'Wi-Fi signal drops frequently in the main library reading hall.',  'IN_REVIEW', 'SVP-1003C3', FALSE, 'STAFF', 3),
  (4, 6,    3, 'Requesting extension of lab hours before final project demos.',     'APPROVED',  'SVP-1004D4', FALSE, NULL,    NULL),
  (5, 4,    1, 'Broken chair near row 4 in Room B-12.',                             'RESOLVED',  'SVP-1005E5', FALSE, 'STAFF', 2);

INSERT INTO meetings (id, complaint_id, starts_at, ends_at, assignee_id, notes) VALUES
  (1, 1, '2026-12-06 11:30:00', '2026-12-06 12:00:00', 2, 'Check HDMI cable and lamp hours with IT technician.'),
  (2, 1, '2026-12-05 09:30:00', '2026-12-05 10:00:00', 2, 'Initial inspection scheduled before 10 AM class.'),
  (3, 3, '2026-12-05 14:00:00', '2026-12-05 14:30:00', 3, 'Meet network admin in library east wing.');

INSERT INTO complaint_resolve_history (id, student_id, complaint_id, resolver_id, meeting_id, resolution_status, resolution_note) VALUES
  (1, 4, 5, 2, NULL, 'RESOLVED', 'Replaced broken chair with a new unit from store.');
