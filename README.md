# InternHub

![](screenshots/demo.gif)

InternHub is a full stack web platform that connects students with internship opportunities and mentors. Students register with their skills, interests, and resume. Companies post internship listings and review applications. Mentors offer guidance to students in their field. The platform covers the complete workflow, from student registration and internship search through applications, shortlisting, interviews, and mentorship connections.

Built as an academic project by Naman Shukla (BT24CS032), Computer Science and Engineering, NIT Mizoram.

## Features

**For students**
- Register with branch, CGPA, skills, and resume
- Browse and search internships by field, duration, and stipend
- Apply to internships and track application status
- Request mentorship from professionals in their field

**For companies**
- Register a company profile
- Post internship listings with role, duration, stipend, and deadline
- Review and shortlist applicants
- Schedule interviews with candidates

**For mentors**
- Create a mentor profile listing expertise and organization
- Receive and accept mentorship requests from students
- Track sessions and mentees

**Platform**
- JWT based authentication with role based access control
- Passwords hashed with bcrypt
- Live platform statistics on the landing page
- Responsive frontend

## Tech stack

| Layer     | Technology                           |
|-----------|--------------------------------------|
| Frontend  | HTML, CSS, JavaScript                |
| Backend   | Python, Flask, SQLAlchemy            |
| Database  | MySQL, with SQLite fallback for local development |
| Auth      | JWT via PyJWT, bcrypt password hashing |

## Database design

The schema is derived from the project ER diagram and includes the following core entities.

- **User** is the base account holding email, password, and role
- **Student** holds the student profile with name, branch, CGPA, and resume, linked to User
- **Company** holds the company profile with name, industry, and location, linked to User
- **Mentor** holds the mentor profile with name, organization, field, and rating, linked to User
- **Internship** is a listing with title, role, duration, stipend, and deadline
- **Application** links a student to an internship with a status
- **Skill** and **StudentSkill** capture student skills as a many to many relationship
- **Interview** is scheduled for an application
- **Mentorship** links a mentor to a student

### Relationships and constraints

- User is a supertype. Student, Company, and Mentor are IS A specializations, each holding a `user_id` foreign key.
- A Company posts zero or more Internship records, a one to many relationship.
- Application resolves the many to many relationship between Student and Internship. A student applies to many internships, and an internship receives many applications.
- StudentSkill resolves the many to many relationship between Student and Skill.
- Mentorship resolves the many to many relationship between Mentor and Student.
- Interview is optionally linked to an Application as a one to one relationship.

Every primary key is NOT NULL and unique. Every foreign key references its parent primary key, which enforces referential integrity. The `User.email` column carries a unique constraint. The composite key on `StudentSkill(student_id, skill_id)` prevents duplicate skill entries per student.

### Normalization

The schema is normalized to Boyce Codd Normal Form.

**First Normal Form.** All attributes are atomic. Skills are not stored as a comma separated list inside Student. They are separated into the Skill and StudentSkill tables.

**Second Normal Form.** There are no partial dependencies. The only composite key is `StudentSkill(student_id, skill_id)`, which has no non key attributes, so no attribute can depend on part of the key. All other tables use a single column primary key.

**Third Normal Form.** There are no transitive dependencies. In every table, non key attributes depend only on the primary key. Company details such as industry and location live in the Company table rather than in Internship, so Internship has no attribute determined by a non key attribute.

**Boyce Codd Normal Form.** Every determinant is a candidate key. Across all tables the only determinants are the primary keys, together with `User.email` and `Skill.skill_name`, which are themselves candidate keys. No non candidate key attribute determines another attribute, so the design satisfies BCNF. Separating Company, Mentor, and Skill into their own tables is what keeps the schema in BCNF. Folding those attributes into Internship or Student would introduce a determinant that is not a candidate key.

## Project structure

```
internhub/
  index.html          Landing page
  internships.html    Browse and search internships
  mentors.html        Mentor directory
  login.html          Log in
  register.html       Sign up as student, company, or mentor
  dashboard.html      Role aware dashboard
  style.css           Styles
  api.js              Frontend API client
  main.js             Shared rendering and auth logic
  backend/
    app.py            Flask app entry point
    routes.py         API routes
    models.py         SQLAlchemy models
    extensions.py     SQLAlchemy instance
    seed_data.py      Optional test data seeder
    requirements.txt  Python dependencies
    .env.example      Environment template
```

## Getting started

### Prerequisites

- Python 3.10 or newer
- MySQL 8. This is optional, since the app falls back to SQLite when no database is configured.

### 1. Set up the database

```sql
CREATE DATABASE internhub;
CREATE USER 'internhub'@'localhost' IDENTIFIED BY 'YourPassword123!';
GRANT ALL PRIVILEGES ON internhub.* TO 'internhub'@'localhost';
FLUSH PRIVILEGES;
```

### 2. Configure the environment

```bash
cd backend
cp .env.example .env
```

Open `.env` and set `DB_USER`, `DB_PASSWORD`, and `DB_NAME`. To skip MySQL entirely, leave `.env` unconfigured and the app will use a local SQLite file.

### 3. Run the backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The backend runs on `http://localhost:5000`. On Windows, activate the virtual environment with `.venv\Scripts\activate`.

### 4. Run the frontend

From the project root, in a second terminal:

```bash
python3 -m http.server 8080
```

Open `http://localhost:8080/index.html`.

## API endpoints

| Method | Path                  | Auth      | Description                    |
|--------|-----------------------|-----------|--------------------------------|
| POST   | /register             | public    | Create an account              |
| POST   | /login                | public    | Log in and receive a JWT       |
| GET    | /platform-stats       | public    | Landing page counts            |
| GET    | /internships          | public    | List internships               |
| POST   | /internships          | company   | Post an internship             |
| GET    | /mentors              | public    | List mentors                   |
| POST   | /apply                | student   | Apply to an internship         |
| GET    | /applications         | student   | The student's own applications |
| GET    | /students/{id}        | logged in | A student profile              |
| GET    | /students/{id}/skills | logged in | A student's skills             |

## Notes

Set a strong `SECRET_KEY` in `.env` for JWT signing in production. The database starts empty, and data appears once users register and companies post internships.

## Screenshots

### Landing page
![Landing page](screenshots/landing.png)

### Browse internships
![Browse internships](screenshots/internships.png)

### Mentors
![Mentors](screenshots/mentors.png)

### Dashboard
![Dashboard](screenshots/dashboard.png)

### ER diagram
![ER diagram](screenshots/er-diagram.png)

## Author

Naman Shukla, BT24CS032
Computer Science and Engineering, NIT Mizoram
[LinkedIn](https://www.linkedin.com/in/naman-shukla-11baa4328)
