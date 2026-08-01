from extensions import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)

class Student(db.Model):
    __tablename__ = 'students'
    student_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    name = db.Column(db.String(255))
    branch = db.Column(db.String(100))
    resume = db.Column(db.Text)
    cgpa = db.Column(db.Numeric(3,2))

class Company(db.Model):
    __tablename__ = 'companies'
    company_id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(255))
    industry = db.Column(db.String(255))
    location = db.Column(db.String(255))

class Internship(db.Model):
    __tablename__ = 'internships'
    internship_id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.company_id'))
    title = db.Column(db.String(255))
    role = db.Column(db.String(255))
    duration = db.Column(db.String(100))
    stipend = db.Column(db.String(100))
    deadline = db.Column(db.Date)
    experience_required = db.Column(db.Integer)

class Application(db.Model):
    __tablename__ = 'applications'
    application_id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'))
    internship_id = db.Column(db.Integer, db.ForeignKey('internships.internship_id'))
    status = db.Column(db.String(50))
    applied_date = db.Column(db.DateTime, default=datetime.utcnow)

class Mentor(db.Model):
    __tablename__ = 'mentors'
    mentor_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255))
    organization = db.Column(db.String(255))
    role = db.Column(db.String(255))
    field = db.Column(db.String(100))
    skills = db.Column(db.String(255))
    bio = db.Column(db.Text)
    mentees_count = db.Column(db.Integer, default=0)
    sessions_count = db.Column(db.Integer, default=0)
    rating = db.Column(db.Numeric(2,1), default=5.0)

class Skill(db.Model):
    __tablename__ = 'skills'
    skill_id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(db.String(255))
    skill_category = db.Column(db.String(255))

class StudentSkill(db.Model):
    __tablename__ = 'student_skills'
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'), primary_key=True)
    skill_id = db.Column(db.Integer, db.ForeignKey('skills.skill_id'), primary_key=True)

class Interview(db.Model):
    __tablename__ = 'interviews'
    interview_id = db.Column(db.Integer, primary_key=True)
    application_id = db.Column(db.Integer, db.ForeignKey('applications.application_id'))
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'))
    date = db.Column(db.Date)
    time = db.Column(db.Time)
    result = db.Column(db.String(50))
