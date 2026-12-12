# Student Complaint Management System

A simple, student-level FastAPI + MySQL + plain HTML/CSS/JS complaint management system with three views:
- **Student / Public (`frontend/index.html`)**: Submit complaints (authenticated student or anonymous), choose a category, and view a student's submitted complaints.
- **Staff Dashboard (`frontend/staff.html`)**: View assigned complaints, view meetings sorted by `starts_at`, add/update meeting notes, and resolve or reject complaints.
- **Admin Dashboard (`frontend/admin.html`)**: View all submitted complaints (with category filter), assign complaints to staff members, or directly approve/reject complaints.

## Setup

1. Create a MySQL database (`complaint_db`) or run `backend/schema.sql`.
2. Copy `backend/.env.example` to `backend/.env` and update your MySQL credentials (`quote_plus` is used in `database.py`, so special characters like `@` in `DB_PASSWORD` work automatically).
3. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
4. Initialize or update tables and seed sample data:
   - Fresh database: run `backend/schema.sql` and then `backend/seed.sql`.
   - Existing database: run `backend/database_changes.sql` and optionally `backend/seed.sql`.
5. Start the FastAPI server:
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```
6. Open `frontend/index.html`, `frontend/staff.html`, or `frontend/admin.html` in your browser (or serve `frontend/` via `python -m http.server 5500`).
