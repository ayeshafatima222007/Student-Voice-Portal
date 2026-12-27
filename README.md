# Student Complaint Management System

A simple, student-level FastAPI + MySQL + plain HTML/CSS/JS complaint management system. There are three kinds of people: students, sub admins and one super admin.

- **Sign in (`frontend/login.html`)**: One sign-in page for everyone. After signing in, each person is sent to the page for their role.
- **Student (`frontend/index.html`)**: Submit complaints, choose a category, and view your own complaints.
- **Sub admin (`frontend/my-complaints.html`)**: Focal person, General admin and Exam admin see the complaints of their own category.
- **Super admin (`frontend/admin.html`)**: Also handles Discipline complaints. Sees the dashboard, creates student and sub admin accounts (`frontend/accounts.html`, `frontend/subadmins.html`), suspends or deletes users (`frontend/users.html`) and edits category descriptions (`frontend/categories.html`).
- **Analytics (`frontend/analytics.html`, super admin)**: Complaints per status and category, average time to resolve, and work done by each admin.
- **Reports (`frontend/reports.html`, super admin)**: Complaints in a date range and category, to print or download as a CSV file for Excel.
- **Notifications (`frontend/notifications.html`, everyone)**: A new complaint notifies the admins of its category; taking, resolving or rejecting it notifies the student. The menu shows the number of unread notifications.

## Setup

1. Create the database:
   - **New database:** run `backend/schema.sql`, then `backend/seed.sql` for sample data.
   - **Existing database:** make a backup, then run only these commands, once and in this order. Skip the first one if `users` already has the `is_active` column. Do not run the whole `database_changes.sql` file: it stops with an error when a column already exists.
     ```sql
     ALTER TABLE complaint_db.users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;
     UPDATE complaint_db.complaints SET status = 'PENDING', assignee_id = NULL WHERE status = 'APPROVED';
     UPDATE complaint_db.complaints SET status = 'PENDING' WHERE status = 'IN_REVIEW' AND assignee_id IS NULL;
     ALTER TABLE complaint_db.complaints MODIFY COLUMN status ENUM('PENDING', 'IN_REVIEW', 'RESOLVED', 'REJECTED') NOT NULL DEFAULT 'PENDING';
     ```
   - Never run `seed.sql` on a database in use: it deletes all data.
   - The `notifications` table is created by the backend when it starts, so it needs no SQL by hand.
2. Copy `backend/.env.example` to `backend/.env` and set your MySQL details (`quote_plus` is used in `database.py`, so special characters like `@` in `DB_PASSWORD` work automatically).
3. Install the backend:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Start the API:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```
5. Serve the pages on port 5500 (the API only accepts browser calls from the addresses in `FRONTEND_ORIGINS`):
   ```bash
   cd frontend
   python -m http.server 5500 --bind 127.0.0.1
   ```
   Then open http://127.0.0.1:5500/login.html. VS Code Live Server is set to the same port.
6. After `seed.sql`, sign in as the super admin with `admin@example.com` and the temporary password `Admin12345`. You must choose a new password at the first sign-in.

## Rules worth knowing

- Passwords need at least 8 characters, with a letter and a number.
- A sign-in stays valid for 12 hours.
- 5 wrong passwords for one email from one computer block that email on that computer for 10 minutes; 100 wrong passwords from one computer block that computer for 10 minutes.

## Browser tests

The `tests` folder has Selenium tests for signing in, signing out, changing a password, the account pages, submitting a complaint, the student page, the Users and Categories pages, the super admin's Overview, and Take, Resolve and Reject. They need Google Chrome and a running MySQL.

```bash
pip install -r backend/requirements.txt -r tests/requirements.txt
python -m pytest tests
```

- The tests make their own database, `complaint_test_db`, with the user and password from `backend/.env`. They never open `complaint_db`.
- They start their own backend (port 8001) and pages (port 5501), so your own ones on 8000 and 5500 can stay open.
- Chrome is hidden. To watch it, set `SHOW_BROWSER=1` first (PowerShell: `$env:SHOW_BROWSER="1"`).
- To only make the empty test database, run `python tests/create_test_database.py`.

## Before going live

- Change `API_URL` in `frontend/js/api.js` to the server's address.
- In `backend/.env`, set `FRONTEND_ORIGINS` to the portal's address and `SHOW_API_DOCS=false`.
- Serve everything over HTTPS, and use a MySQL user that can only reach the portal's database.
- If the API runs behind a proxy, the proxy must pass the visitor's real IP address, or every visitor shares one wrong-password count.
