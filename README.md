<div align="center">

# Student Voice Portal (SVP)

**Raise your voice. Follow it until it's resolved.**

An online complaint system for the Department of Computer Science, UET Lahore.<br>
Students send a complaint, it goes straight to the right person, and they can follow every step.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![JavaScript](https://img.shields.io/badge/HTML%20%7C%20CSS%20%7C%20JavaScript-1F4E9E)
![Selenium](https://img.shields.io/badge/Tested%20with-Selenium-43B02A?logo=selenium&logoColor=white)

**[Open the live website](https://student-voice-portal.up.railway.app/home.html)** · **[Watch the demo](#project-demonstration)** · [Run it on your laptop](#run-it-on-your-laptop) · [Screenshots](#a-tour-in-pictures) · [Team](#project-team)

<img src="docs/screenshots/00-cover.jpg" alt="Student Voice Portal on a laptop and a phone" width="100%">

</div>

## Contents

- [What is the Student Voice Portal?](#what-is-the-student-voice-portal)
- [Project Demonstration](#project-demonstration)
- [How it works](#how-it-works)
- [Who uses it](#who-uses-it)
- [Main features](#main-features)
- [A tour in pictures](#a-tour-in-pictures)
- [Built with](#built-with)
- [Run it on your laptop](#run-it-on-your-laptop)
- [Rules worth knowing](#rules-worth-knowing)
- [Browser tests](#browser-tests)
- [Project structure](#project-structure)
- [For developers](#for-developers)
- [Project team](#project-team)

## What is the Student Voice Portal?

Imagine the Wi-Fi in your lab stops working, or your exam result has a mistake. Who do you tell? Without one clear place to go, you may ask several offices, and you may never learn what happened to your request.

The Student Voice Portal gives students **one place** for this. A student signs in, picks a category and writes the problem. The portal sends it to the person who handles that kind of problem. The student gets a reference ID, like a parcel tracking number, and can follow the complaint until it is closed.

| Without the portal | With the portal |
|---|---|
| You have to find out whom to ask | The category you choose decides who handles it |
| A complaint can be forgotten | Every complaint is saved with its own reference ID |
| You don't know what is happening | You see the status, and who took your complaint |
| You have to keep asking for news | You get a notification at every step |
| Nobody sees the full picture | The super admin sees totals, analytics and reports |

## Project Demonstration

**Watch the Project Demo** (3 min 34 s, with sound and English captions)

See how a complaint travels from the student to the right admin, and back with an answer.

https://github.com/user-attachments/assets/9f07eabc-ae87-44df-a117-d7eded9e0193

[Full HD version](docs/videos/student-voice-portal-demo.mp4) · [Narration script](docs/videos/narration-script.md) · [How the video was made](docs/videos/production-report.md)

> The people, complaints and numbers in the video are made up for the demonstration.

## How it works

```mermaid
flowchart LR
    A[Student sends a complaint] --> B[Pending]
    B -->|An admin of that category takes it| C[In Review]
    C -->|Closed with a note| D[Resolved]
    C -->|Not accepted| E[Rejected]
```

1. **Submit.** The student chooses a category and describes the problem. The complaint starts as **Pending**.
2. **Take.** The admins of that category are notified. One of them takes the complaint, and it becomes **In Review**. Nobody else can take it now.
3. **Close.** That same admin marks it **Resolved**, with a note that explains what was done, or **Rejected**.
4. **Stay informed.** The student gets a notification when the complaint is taken, resolved or rejected.

### Which category goes to whom?

| Category | Examples | Handled by |
|---|---|---|
| **Discipline** | Behaviour, harassment, ragging, breaking university rules | Super admin |
| **Scholarship** | Scholarships, fee concessions, financial aid | Focal person |
| **General** | Classrooms, labs, Wi-Fi, hostel, transport | General admin |
| **Exam** | Exam schedules, papers, results, rechecking | Exam admin |

> Complaints against teachers are not accepted.

## Who uses it

There are three kinds of users. Everyone uses the same sign-in page, and the portal opens the right pages for each person.

| User | What they can do |
|---|---|
| **Student** | Send complaints, follow their status, read the resolution note |
| **Sub admin**<br>(Focal person, General admin, Exam admin) | See the complaints of their own category, take them, then resolve or reject them |
| **Super admin** | Handle Discipline complaints, manage all accounts and categories, see analytics and reports |

There is no public sign-up. The super admin creates every account with a temporary password, and the person must choose a new one at the first sign-in.

## Main features

- **Right person, first time:** each complaint goes to the admins of its category.
- **Clear status:** Pending, In Review, Resolved or Rejected.
- **Notifications:** for students and admins, with an unread count in the menu.
- **Search and filters:** admins can find a complaint quickly.
- **Dashboard and analytics:** complaints by status and category, average time to resolve, and the work done by each admin.
- **Reports:** choose dates and a category, then print the report or download it as a CSV file for Excel.
- **Account management:** add, edit, suspend or delete users, and reset a forgotten password.
- **Safe sign-in:** passwords are stored hashed, and repeated wrong passwords are blocked for a while.
- **Works on phones:** the pages adjust to small screens.

## A tour in pictures

*All names and complaints in these pictures are made up.*

### The first pages

| Home page | Sign in |
|:---:|:---:|
| <img src="docs/screenshots/01-home.jpg" alt="Home page of the portal"> | <img src="docs/screenshots/02-sign-in.jpg" alt="Sign-in page"> |
| Anyone can open it and read how the portal works | One sign-in page for everyone |

### Student

| My complaints | Add a complaint |
|:---:|:---:|
| <img src="docs/screenshots/03-student-complaints.jpg" alt="A student's list of complaints with their status"> | <img src="docs/screenshots/04-new-complaint.jpg" alt="Form to add a new complaint"> |
| Every complaint with its status and reference ID | Choose a category and describe the problem |
| **Resolution note** | **Notifications** |
| <img src="docs/screenshots/05-resolution-note.jpg" alt="Note that explains how a complaint was resolved"> | <img src="docs/screenshots/06-student-notifications.jpg" alt="A student's notifications"> |
| Read how the problem was solved | Know when something changes |

### Sub admin

| Overview | Resolve a complaint |
|:---:|:---:|
| <img src="docs/screenshots/07-sub-admin-overview.jpg" alt="Sub admin overview page"> | <img src="docs/screenshots/08-resolve-complaint.jpg" alt="Sub admin writing a resolution note"> |
| What is waiting, and what you have taken | Close it with a note for the student |

### Super admin

| Overview | Analytics |
|:---:|:---:|
| <img src="docs/screenshots/09-super-admin-overview.jpg" alt="Super admin overview with totals"> | <img src="docs/screenshots/11-analytics.jpg" alt="Analytics page"> |
| All complaints of the department at a glance | Time to resolve, and work done by each admin |
| **Reports** | **Users** |
| <img src="docs/screenshots/12-reports.jpg" alt="Reports page with filters"> | <img src="docs/screenshots/13-users.jpg" alt="Users page"> |
| Print a report, or download it for Excel | Manage everyone in one place |

<details>
<summary><b>More screenshots</b> (click to open)</summary>

<br>

| | |
|:---:|:---:|
| <img src="docs/screenshots/17-mobile.jpg" alt="The portal on a phone"><br>On a phone | <img src="docs/screenshots/18-home-features.jpg" alt="Features part of the home page"><br>Home page: features |
| <img src="docs/screenshots/19-first-sign-in.jpg" alt="Changing the temporary password"><br>First sign-in: choose your own password | <img src="docs/screenshots/20-search-complaints.jpg" alt="Searching complaints"><br>Search complaints |
| <img src="docs/screenshots/21-sub-admin-notifications.jpg" alt="Notifications of a sub admin"><br>Sub admin notifications | <img src="docs/screenshots/10-discipline-complaints.jpg" alt="Discipline complaints"><br>Discipline complaints |
| <img src="docs/screenshots/14-student-accounts.jpg" alt="Student accounts page"><br>Student accounts | <img src="docs/screenshots/22-add-student.jpg" alt="Form to add a student"><br>Add a student |
| <img src="docs/screenshots/15-sub-admin-accounts.jpg" alt="Sub admin accounts page"><br>Sub admin accounts | <img src="docs/screenshots/23-add-sub-admin.jpg" alt="Form to add a sub admin"><br>Add a sub admin |
| <img src="docs/screenshots/24-suspended-user.jpg" alt="A suspended user"><br>Suspend a user | <img src="docs/screenshots/25-reset-password.jpg" alt="Resetting a password"><br>Reset a forgotten password |
| <img src="docs/screenshots/16-categories.jpg" alt="Categories page"><br>Edit category descriptions | |

</details>

## Built with

| Part | Technology | What it does |
|---|---|---|
| Pages (frontend) | HTML, CSS, JavaScript | What you see in the browser |
| Server (backend) | Python, FastAPI, SQLAlchemy | Checks the rules and handles every request |
| Database | MySQL | Keeps the users, complaints and notifications |
| Tests | Pytest, Selenium | Click through the website like a real user |

```mermaid
flowchart LR
    A[Browser<br>HTML, CSS, JavaScript] <--> B[Server<br>FastAPI] <--> C[(Database<br>MySQL)]
```

## Run it on your laptop

Run the commands in a terminal: **PowerShell** on Windows, **Terminal** on macOS or Linux.

### What you need first

| Program | Where to get it | Note |
|---|---|---|
| Git | [git-scm.com](https://git-scm.com/downloads) | Copies the project to your laptop |
| Python 3.10 or newer | [python.org](https://www.python.org/downloads/) | On Windows, tick **Add python.exe to PATH** in the installer |
| MySQL Server 8 or newer | [dev.mysql.com](https://dev.mysql.com/downloads/) | Remember the root password you choose. MySQL Workbench is useful too |

### Step 1: Clone the project

```bash
git clone https://github.com/ayeshafatima222007/Student-Voice-Portal.git
cd Student-Voice-Portal
```

### Step 2: Create the database

**With MySQL Workbench:** connect to your local MySQL, choose **File > Open SQL Script**, open `backend/schema.sql` and click the lightning button. Then do the same with `backend/seed.sql`.

**Or in the terminal**, from the project folder (it asks for your MySQL password each time):

```bash
mysql -u root -p -e "source backend/schema.sql"
mysql -u root -p -e "source backend/seed.sql"
```

The first file makes the empty tables. The second adds the four categories, the super admin and a few sample complaints.

> **Warning:** `seed.sql` deletes everything in the database first. Never run it on a database that is in use.

### Step 3: Install the backend

**Windows (PowerShell)**

```powershell
cd backend
python -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS or Linux**

```bash
cd backend
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

### Step 4: Add your MySQL password

Open the new file `backend/.env` in any editor and replace `root@123` with your own MySQL password. Special characters such as `@` are fine.

```ini
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=complaint_db
```

Leave the other lines as they are. Git ignores this file, so your password stays on your laptop.

### Step 5: Start the backend

Still in the `backend` folder:

**Windows (PowerShell)**

```powershell
.\venv\Scripts\python -m uvicorn app.main:app --reload
```

**macOS or Linux**

```bash
./venv/bin/python -m uvicorn app.main:app --reload
```

Wait for `Application startup complete`, and **keep this terminal open**.

### Step 6: Start the pages

Open a **second terminal** in the project folder (on macOS or Linux, write `python3`):

```bash
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```

Keep this one open too. VS Code Live Server also works, because it is set to the same port.

### Step 7: Open the portal

Go to **http://127.0.0.1:5500/home.html**, click **Sign in**, and use the sample super admin:

| Email | Temporary password |
|---|---|
| `admin@example.com` | `Admin12345` |

This login comes from `seed.sql` and works only on the copy you run on your own laptop, not on the live website. The portal asks you to choose a new password. After that, you are in.

### Try the whole journey

1. As the super admin, open **Sub admin accounts** and add a **General admin**.
2. Open **Student accounts** and add a student. The email must end with `@student.uet.edu.pk`, but it does not have to be real.
3. Open a **private (incognito) window**, sign in as the student, and send a **General** complaint.
4. Sign out, sign in as the General admin, take the complaint and resolve it with a note.
5. Sign in as the student again. The notification and the note are there.

**To stop**, press `Ctrl + C` in both terminals. Next time, make sure that MySQL is running and repeat only steps 5, 6 and 7.

### If something goes wrong

| Problem | What to do |
|---|---|
| `python` or `git` is not recognized | Install it, then open a new terminal. For Python on Windows, tick **Add python.exe to PATH** |
| `mysql` is not recognized | Use the MySQL Workbench way in step 2 |
| "The database is not available right now" | Check that MySQL is running and that the password in `backend/.env` is right, then restart the backend |
| The page opens but sign-in doesn't work | Check that the backend terminal is still running, and that the address starts with `http://127.0.0.1:5500` |
| "Too many wrong tries" | Wait 10 minutes, or restart the backend |
| Port 8000 or 5500 is already in use | Close the other program or terminal that uses it |

## Rules worth knowing

- A student can have **2 open complaints** at a time (Pending or In Review).
- Only the admin who took a complaint can resolve or reject it.
- Passwords need at least 8 characters, with a letter and a number.
- A sign-in stays valid for 12 hours. Signing in somewhere else signs you out here.
- 5 wrong passwords for one email from one computer block that email on that computer for 10 minutes; 100 wrong passwords from one computer block that computer for 10 minutes.
- A person who has closed complaints can't be deleted, only suspended, so the history stays complete.

## Browser tests

The `tests` folder has Selenium tests that open Chrome and use the website like a real person. They cover signing in and out, changing a password, the account pages, submitting a complaint, the student page, the Users and Categories pages, the super admin's Overview, and Take, Resolve and Reject.

You need Google Chrome, a running MySQL and a filled-in `backend/.env`. Run these from the project folder:

**Windows (PowerShell)**

```powershell
.\backend\venv\Scripts\python -m pip install -r tests/requirements.txt
.\backend\venv\Scripts\python -m pytest tests/test_sign_in.py
```

**macOS or Linux**

```bash
./backend/venv/bin/python -m pip install -r tests/requirements.txt
./backend/venv/bin/python -m pytest tests/test_sign_in.py
```

- Change the file name to run another test file, or use only `tests` to run them all. Running one file at a time is more reliable, because the files share one test database and can affect each other in a full run.
- The tests make their own database, `complaint_test_db`, with the user and password from `backend/.env`. They never open `complaint_db`.
- They start their own backend (port 8001) and pages (port 5501), so your own ones on 8000 and 5500 can stay open.
- Chrome is hidden. To watch it, set `SHOW_BROWSER=1` first (PowerShell: `$env:SHOW_BROWSER="1"`).
- To only make the empty test database, run `tests/create_test_database.py` with the same Python.

## Project structure

```text
Student-Voice-Portal/
├── backend/
│   ├── app/
│   │   ├── main.py              starts the API
│   │   ├── database.py          connects to MySQL
│   │   ├── models.py            the database tables
│   │   ├── schemas.py           checks the data that comes in and goes out
│   │   └── routers/             one file for each feature
│   ├── schema.sql               creates the tables
│   ├── seed.sql                 sample data
│   ├── database_changes.sql     changes for older databases
│   ├── requirements.txt         Python packages
│   └── .env.example             copy this to .env
├── frontend/
│   ├── home.html, login.html    pages for everyone
│   ├── index.html               student page
│   ├── my-complaints.html       sub admin page
│   ├── admin.html               super admin overview
│   ├── css/ and js/             design and page code
│   └── ...                      the other pages
├── tests/                       Selenium browser tests
├── docs/screenshots/            pictures for this README
├── docs/videos/                 demo video, captions and script
└── video-source/                code that made the demo video
```

## For developers

**API docs:** while the backend is running, open http://127.0.0.1:8000/docs to see and try every request.

<details>
<summary><b>Update an older database</b></summary>

<br>

A new database only needs `schema.sql` and `seed.sql`. For an existing one, make a backup, then run only these commands, once and in this order. Skip the first one if `users` already has the `is_active` column. Do not run the whole `database_changes.sql` file: it stops with an error when a column already exists.

```sql
ALTER TABLE complaint_db.users ADD COLUMN is_active BOOLEAN NOT NULL DEFAULT TRUE;
UPDATE complaint_db.complaints SET status = 'PENDING', assignee_id = NULL WHERE status = 'APPROVED';
UPDATE complaint_db.complaints SET status = 'PENDING' WHERE status = 'IN_REVIEW' AND assignee_id IS NULL;
ALTER TABLE complaint_db.complaints MODIFY COLUMN status ENUM('PENDING', 'IN_REVIEW', 'RESOLVED', 'REJECTED') NOT NULL DEFAULT 'PENDING';
```

The backend creates the `notifications` table when it starts, so it needs no SQL by hand.

</details>

<details>
<summary><b>Before going live</b></summary>

<br>

- Change the super admin's sample password.
- Change `API_URL` in `frontend/js/api.js` to the server's address.
- In `backend/.env`, set `FRONTEND_ORIGINS` to the portal's address and `SHOW_API_DOCS=false`.
- Serve everything over HTTPS, and use a MySQL user that can only reach the portal's database.
- If the API runs behind a proxy, the proxy must pass the visitor's real IP address, or every visitor shares one wrong-password count.

</details>

## Project team

| Name | Role |
|---|---|
| **Ayesha Fatima** | Team Lead |
| **Luqman Butt** | Member |
| **Uswa Nawaz** | Member |
| **Tasbiha Shahbaz** | Member |
| **Fareena Zafar** | Member |

<div align="center">

A student project of the Department of Computer Science, UET Lahore.

</div>
