# Narration script

Length 3:34.4. The times come from the film itself.

## Opening (0:00.0 to 0:12.1)

- **0:02.6** Every student deserves to be heard.
- **0:06.8** This is the Student Voice Portal.

## The problem (0:12.1 to 0:28.2)

- **0:12.9** When something goes wrong, it isn't always clear whom to ask, or what happens next.
- **0:18.3** A complaint should not disappear after submission.
- **0:21.5** Students need a clear way to report an issue, track its progress, and understand its outcome.

## Student (0:28.2 to 1:03.2)

- **0:29.7** With Student Voice Portal, students submit complaints through one centralized system.
- **0:35.2** There is no public sign-up. The super admin creates each account, and the temporary password must be changed at the first sign-in.
- **0:44.0** The student chooses a category, and describes the problem.
- **0:51.3** Each complaint receives a unique reference ID, making it easy to follow its journey from submission to closure.
- **0:58.9** A student can have two open complaints at a time.

## Category routing (1:03.2 to 1:18.3)

- **1:04.6** The category decides who receives it.
- **1:07.3** Discipline goes to the super admin.
- **1:09.8** Scholarship, to the focal person.
- **1:12.1** General, to the general admin.
- **1:14.2** And Exam, to the exam admin.

## Sub admin (1:18.3 to 1:49.3)

- **1:19.7** Each sub admin sees only the complaints of their own category.
- **1:24.1** They can search, filter by status, and take responsibility for a complaint.
- **1:29.6** Once it is taken, it moves to In Review, and only that person can close it.
- **1:35.2** They resolve it with a note that explains the outcome.
- **1:40.4** Or, they reject it.
- **1:43.2** The student is notified at every step, and can read exactly what was done.

## Super admin (1:49.3 to 2:16.1)

- **1:50.9** The super admin oversees the whole department from one place.
- **1:55.5** They handle Discipline complaints,
- **1:58.2** create student accounts,
- **2:00.8** add sub admins and assign their roles,
- **2:04.4** suspend or reactivate access,
- **2:07.7** reset forgotten passwords,
- **2:10.4** and keep the category descriptions up to date.

## Analytics and reports (2:16.1 to 2:38.9)

- **2:17.5** Beyond individual complaints, the department can see the patterns.
- **2:21.9** Totals by status and category, the average time to resolve, and the work done by each admin.
- **2:29.0** Reports can be filtered by date and category,
- **2:33.3** then printed, or exported as a CSV file for Excel.

## Safeguards (2:38.9 to 2:55.3)

- **2:40.2** Built-in safeguards keep the process accountable.
- **2:43.6** Passwords are hashed with bcrypt, and access depends on the role.
- **2:47.8** Repeated wrong passwords are blocked, and a session ends after twelve hours.

## Architecture (2:55.3 to 3:12.8)

- **2:56.6** Under the interface, a responsive web frontend talks to a Python FastAPI backend, with SQLAlchemy and a MySQL database.
- **3:06.7** Pytest and Selenium check the real pages in a real browser.

## Brand reveal (3:12.8 to 3:19.9)

- **3:14.2** Raise your voice. Follow it until it's resolved.

## The team (3:19.9 to 3:34.4)

*No voice. Music only, while the names are on screen.*
