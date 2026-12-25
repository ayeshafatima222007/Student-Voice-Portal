USE complaint_db;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE complaint_resolve_history;
TRUNCATE TABLE complaints;
TRUNCATE TABLE complaint_categories;
TRUNCATE TABLE users;
SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO users (id, role, reg_no, name) VALUES
  (1, 'ADMIN',   NULL,          'Dr. Tariq Mahmood'),
  (4, 'STUDENT', 'FA23-BCS-01', 'Zainab Fatima'),
  (5, 'STUDENT', 'FA23-BCS-02', 'Hamza Raza'),
  (6, 'STUDENT', 'FA23-BCS-03', 'Usman Ali');

INSERT INTO complaint_categories (id, name, description) VALUES
  (1, 'Discipline', 'Behaviour, harassment, ragging and breaking university rules'),
  (2, 'Scholarship', 'Scholarships, fee concessions and financial aid'),
  (3, 'General', 'Classrooms, labs, Wi-Fi, hostel, transport and other general issues'),
  (4, 'Exam', 'Exam schedules, papers, results and rechecking');

INSERT INTO complaints (id, user_id, category_id, description, status, ref_id, assigned_role, assignee_id) VALUES
  (1, 4,    3, 'Projector in Lab 3 flickers continuously during morning lectures.', 'IN_REVIEW', 'SVP-1001A1', NULL, NULL),
  (3, 5,    3, 'Wi-Fi signal drops frequently in the main library reading hall.',  'IN_REVIEW', 'SVP-1003C3', NULL, NULL),
  (4, 6,    3, 'Requesting extension of lab hours before final project demos.',     'PENDING',   'SVP-1004D4', NULL, NULL),
  (5, 4,    3, 'Broken chair near row 4 in Room B-12.',                             'RESOLVED',  'SVP-1005E5', NULL, NULL);

INSERT INTO complaint_resolve_history (id, student_id, complaint_id, resolver_id, resolution_status, resolution_note) VALUES
  (1, 4, 5, 1, 'RESOLVED', 'Replaced broken chair with a new unit from store.');