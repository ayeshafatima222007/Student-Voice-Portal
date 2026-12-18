# Student Complaint Management System

A simple, student-level FastAPI + MySQL + plain HTML/CSS/JS complaint management system. There are three kinds of people: students, sub admins and one super admin.

- **Sign in (`frontend/login.html`)**: One sign-in page for everyone. After signing in, each person is sent to the page for their role.
- **Student (`frontend/index.html`)**: Submit complaints, choose a category, and view your own complaints.
- **Sub admin (`frontend/my-complaints.html`)**: Focal person, General admin and Exam admin see the complaints of their own category.
- **Super admin (`frontend/admin.html`)**: Also handles Discipline complaints. Creates student and sub admin accounts (`frontend/accounts.html`, `frontend/subadmins.html`).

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
6. Open `frontend/login.html` in your browser (or serve `frontend/` via `python -m http.server 5500`).
