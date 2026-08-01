# InternHub — Student Internships & Mentorship Platform

InternHub is a full-stack web platform that connects students with internship
opportunities and mentors. Students register with their skills, interests, and
resume; companies post internship listings and review applications; and mentors
offer guidance to students in their field. The platform supports the full
workflow: student registration, internship search, applications, shortlisting,
interviews, and mentorship connections.

Built as an academic project by **Naman Shukla (BT24CS032)**, CSE, NIT Mizoram.

---

## Demo

![InternHub demo](screenshots/demo.gif)

## Screenshots

### Landing page
![Landing page](screenshots/landing.png)

### Browse internships
![Internships](screenshots/internships.png)

### Mentors
![Mentors](screenshots/mentors.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### ER diagram
![ER diagram](screenshots/er-diagram.png)

---

## Features

**Students**
- Register with branch, CGPA, skills, and resume
- Browse and search internships by field, duration, and stipend
- Apply to internships and track application status
- Request mentorship from professionals in their field

**Companies**
- Register a company profile
- Post internship listings with role, duration, stipend, and deadline
- Review and shortlist applicants
- Schedule interviews with candidates

**Mentors**
- Create a mentor profile listing expertise and organization
- Receive and accept mentorship requests from students
- Track sessions and mentees

**Platform**
- JWT-based authentication with role-based access control
- Passwords hashed with bcrypt
- Live platform statistics on the landing page
- Responsive, single-page-style frontend

---

## Tech stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Frontend  | HTML, CSS, JavaScript (no framework)|
| Backend   | Python, Flask, SQLAlchemy           |
| Database  | MySQL (SQLite fallback for local dev)|
| Auth      | JWT (PyJWT), bcrypt password hashing|

---

## Database design

The schema is derived from the project's ER diagram and includes the following
core entities:

- **User** — base account (email, password, role)
- **Student** — student profile (name, branch, CGPA, resume); linked to User
- **Company** — company profile (name, industry, location); linked to User
- **Mentor** — mentor profile (name, organization, field, skills, rating); linked to User
- **Internship** — listing (title, role, duration, stipend, deadline)
- **Application** — links a student to an internship with a status
- **Skill** / **StudentSkill** — student skills (many-to-many)
- **Interview** — interview scheduled for an application
- **Mentorship** — links a mentor to a student

### Relationships and constraints

- `User` is a supertype; `Student`, `Company`, and `Mentor` are IS-A specializations, each holding a `user_id` foreign key.
- `Company` POSTS zero or more `Internship` records (one-to-many).
- `Application` resolves the many-to-many between `Student` and `Internship` (a student applies to many internships; an internship receives many applications).
- `StudentSkill` resolves the many-to-many between `Student` and `Skill`.
- `Mentorship` resolves the many-to-many between `Mentor` and `Student`.
- `Interview` is optionally linked one-to-one to an `Application`.

Constraint rules: every primary key is `NOT NULL` and unique; every foreign key
references its parent's primary key, enforcing referential integrity;
`User.email` carries a unique constraint; and the composite key
`StudentSkill(student_id, skill_id)` prevents duplicate skill entries per student.

### Normalization (up to BCNF)

The schema is normalized to Boyce-Codd Normal Form.

**1NF** — all attributes are atomic. Skills are not stored as a comma-separated
list inside `Student`; they are separated into `Skill` and `StudentSkill`.

**2NF** — no partial dependencies. The only composite key is
`StudentSkill(student_id, skill_id)`, which has no non-key attributes, so no
attribute can depend on part of the key. All other tables have single-column
primary keys.

**3NF** — no transitive dependencies. In every table, non-key attributes depend
only on the primary key. For example, company details such as `industry` and
`location` live in `Company`, not in `Internship`, so `Internship` has no
attribute determined by a non-key attribute.

**BCNF** — every determinant is a candidate key. Across all tables, the only
determinants are the primary keys (plus `User.email` and `Skill.skill_name`,
which are themselves candidate keys). No non-candidate-key attribute determines
another attribute, so the design satisfies BCNF. Separating `Company`, `Mentor`,
and `Skill` into their own tables is what keeps the schema in BCNF; folding those
attributes into `Internship` or `Student` would introduce a determinant that is
not a candidate key.

---

## Project structure

```
internhub/
├── index.html          Landing page
├── internships.html    Browse / search internships
├── mentors.html        Mentor directory
├── login.html          Log in
├── register.html       Sign up (student / company / mentor)
├── dashboard.html      Role-aware dashboard
├── style.css           Styles
├── api.js              Frontend API client
├── main.js             Shared rendering and auth logic
└── backend/
    ├── app.py          Flask app entry point
    ├── routes.py       API routes
    ├── models.py       SQLAlchemy models
    ├── extensions.py   SQLAlchemy instance
    ├── seed_data.py    Optional test-data seeder
    ├── requirements.txt
    └── .env.example    Environment template
```

---

## Getting started

### Prerequisites
- Python 3.10+
- MySQL 8 (optional — the app falls back to SQLite if not configured)

### 1. Set up the database (MySQL)

```sql
CREATE DATABASE internhub;
CREATE USER 'internhub'@'localhost' IDENTIFIED BY 'YourPassword123!';
GRANT ALL PRIVILEGES ON internhub.* TO 'internhub'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Configure environment

```bash
cd backend
cp .env.example .env
# edit .env and set DB_USER, DB_PASSWORD, DB_NAME
```

> To skip MySQL entirely, leave `.env` unconfigured — the app uses a local
> SQLite file automatically.

### 3. Run the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                      # runs on http://localhost:5000
```

### 4. Run the frontend

```bash
# from the project root, in a second terminal
python3 -m http.server 8080
```

Open <http://localhost:8080/index.html>.

---

## API endpoints

| Method | Path                  | Auth      | Description                    |
|--------|-----------------------|-----------|--------------------------------|
| POST   | /register             | —         | Create an account              |
| POST   | /login                | —         | Log in, returns a JWT          |
| GET    | /platform-stats       | —         | Landing-page counts            |
| GET    | /internships          | —         | List internships               |
| POST   | /internships          | company   | Post an internship             |
| GET    | /mentors              | —         | List mentors                   |
| POST   | /apply                | student   | Apply to an internship         |
| GET    | /applications         | student   | The student's own applications |
| GET    | /students/<id>        | logged in | A student profile              |
| GET    | /students/<id>/skills | logged in | A student's skills             |

---

## Notes

- Set a strong `SECRET_KEY` in `.env` for JWT signing in production.
- The database starts empty; data appears once users register and companies
  post internships.

---

## Author

**Naman Shukla** — BT24CS032
Computer Science and Engineering, NIT Mizoram
[LinkedIn](https://www.linkedin.com/in/naman-shukla-11baa4328)
