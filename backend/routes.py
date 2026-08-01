from flask import request, jsonify
from models import User, Student, Internship, Company, Application, Mentor, Skill, StudentSkill, Interview
from extensions import db
import bcrypt
import jwt
import os
from datetime import datetime, timezone, timedelta
from functools import wraps

SECRET = os.getenv("SECRET_KEY")
if not SECRET:
    SECRET = "temporary_dev_key_change_this_immediately_in_env"


def make_token(user_id, role):
    payload = {
        "user_id": user_id,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }
    return jwt.encode(payload, SECRET, algorithm="HS256")


def decode_token(token):
    return jwt.decode(token, SECRET, algorithms=["HS256"])


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            return jsonify({"success": False, "error": "Missing or malformed token"}), 401
        try:
            payload = decode_token(auth.split(" ", 1)[1])
            request.current_user = payload
        except Exception:
            return jsonify({"success": False, "error": "Invalid or expired token"}), 401
        return f(*args, **kwargs)
    return wrapper


def role_required(role):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if request.current_user.get("role") != role:
                return jsonify({"success": False, "error": f"Unauthorized. {role} role required."}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator


def register_routes(app):

    @app.route("/")
    def home():
        return jsonify({"message": "InternHub API running"})

    # ---------- Auth ----------
    @app.route("/register", methods=["POST"])
    def register():
        data = request.json or {}
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        name = data.get("name", "").strip()
        role = data.get("role", "student")

        if not email or not password or not name:
            return jsonify({"success": False, "error": "Missing required fields"}), 400

        if User.query.filter_by(email=email).first():
            return jsonify({"success": False, "error": "Email already registered"}), 409

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        user = User(email=email, password=hashed, role=role)
        db.session.add(user)
        db.session.flush()

        if role == "student":
            db.session.add(Student(user_id=user.user_id, name=name))
        elif role == "company":
            db.session.add(Company(company_name=name, industry="TBD"))
        elif role == "mentor":
            db.session.add(Mentor(name=name, organization="TBD"))

        db.session.commit()
        return jsonify({"success": True}), 201

    @app.route("/login", methods=["POST"])
    def login():
        data = request.json or {}
        user = User.query.filter_by(email=data.get("email", "").strip().lower()).first()

        if not user or not bcrypt.checkpw(data.get("password", "").encode(), user.password.encode()):
            return jsonify({"success": False, "error": {"message": "Invalid credentials"}}), 401

        res_user = {"user_id": user.user_id, "email": user.email, "role": user.role,
                    "name": user.email.split("@")[0]}

        if user.role == "student":
            s = Student.query.filter_by(user_id=user.user_id).first()
            if s:
                res_user.update({"name": s.name, "student_id": s.student_id})
        elif user.role == "company":
            c = Company.query.filter(Company.company_name.ilike(user.email.split("@")[0])).first()
            if c:
                res_user.update({"name": c.company_name, "company_id": c.company_id})
        elif user.role == "mentor":
            m = Mentor.query.filter_by(name=user.email.split("@")[0]).first()
            if m:
                res_user.update({"name": m.name, "mentor_id": m.mentor_id})

        return jsonify({"success": True, "token": make_token(user.user_id, user.role), "user": res_user})

    # ---------- Public data ----------
    @app.route("/platform-stats", methods=["GET"])
    def platform_stats():
        return jsonify({
            "success": True,
            "internships": Internship.query.count(),
            "mentors": Mentor.query.count(),
            "students": Student.query.count(),
        })

    @app.route("/internships", methods=["GET"])
    def get_internships():
        rows = db.session.query(Internship, Company).join(Company).all()
        return jsonify([{
            "internship_id": i.internship_id,
            "title": i.title,
            "role": i.role,
            "company_name": c.company_name,
            "location": c.location,
            "duration": i.duration,
            "stipend": i.stipend or "Unpaid",
            "deadline": i.deadline.isoformat() if i.deadline else None,
        } for i, c in rows])

    @app.route("/mentors", methods=["GET"])
    def get_mentors():
        mentors = Mentor.query.all()
        return jsonify([{
            "mentor_id": m.mentor_id,
            "name": m.name,
            "organization": m.organization,
            "role": m.role,
            "field": m.field,
            "skills": m.skills,
            "bio": m.bio,
            "mentees_count": m.mentees_count,
            "sessions_count": m.sessions_count,
            "rating": float(m.rating) if m.rating is not None else 0.0,
        } for m in mentors])

    # ---------- Company actions ----------
    @app.route("/internships", methods=["POST"])
    @login_required
    @role_required("company")
    def create_internship():
        data = request.json or {}
        company = Company.query.first()
        if not company:
            return jsonify({"success": False, "error": "No company profile found"}), 400

        new_job = Internship(
            company_id=company.company_id,
            title=data["title"],
            role=data.get("role", "Engineering"),
            duration=data.get("duration"),
            stipend=data.get("stipend"),
            deadline=datetime.strptime(data["deadline"], "%Y-%m-%d").date() if data.get("deadline") else None,
        )
        db.session.add(new_job)
        db.session.commit()
        return jsonify({"success": True}), 201

    @app.route("/interviews", methods=["POST"])
    @login_required
    @role_required("company")
    def schedule_interview():
        return jsonify({"success": True, "message": "Interview scheduled"})

    # ---------- Student actions ----------
    @app.route("/apply", methods=["POST"])
    @login_required
    @role_required("student")
    def apply_internship():
        data = request.json or {}
        student = Student.query.filter_by(user_id=request.current_user["user_id"]).first()
        iid = data.get("internship_id")

        if Application.query.filter_by(student_id=student.student_id, internship_id=iid).first():
            return jsonify({"success": False, "message": "Already applied"}), 400

        new_app = Application(student_id=student.student_id, internship_id=iid, status="applied")
        db.session.add(new_app)
        db.session.commit()
        return jsonify({"success": True})

    @app.route("/applications", methods=["GET"])
    @login_required
    @role_required("student")
    def my_applications():
        student = Student.query.filter_by(user_id=request.current_user["user_id"]).first()
        if not student:
            return jsonify([])
        rows = (
            db.session.query(Application, Internship, Company)
            .join(Internship, Application.internship_id == Internship.internship_id)
            .join(Company, Internship.company_id == Company.company_id)
            .filter(Application.student_id == student.student_id)
            .all()
        )
        return jsonify([{
            "application_id": a.application_id,
            "title": i.title,
            "company_name": c.company_name,
            "stipend": i.stipend or "Unpaid",
            "status": a.status,
            "applied_date": a.applied_date.isoformat() if a.applied_date else None,
        } for a, i, c in rows])

    @app.route("/students/<int:sid>", methods=["GET"])
    @login_required
    def get_student(sid):
        s = Student.query.get_or_404(sid)
        return jsonify({"name": s.name, "branch": s.branch,
                        "cgpa": float(s.cgpa or 0), "resume": s.resume})

    @app.route("/students/<int:sid>/skills", methods=["GET"])
    @login_required
    def get_student_skills(sid):
        skills = db.session.query(Skill).join(StudentSkill).filter(StudentSkill.student_id == sid).all()
        return jsonify([{"skill_id": sk.skill_id, "skill_name": sk.skill_name} for sk in skills])

    @app.errorhandler(Exception)
    def handle_error(e):
        app.logger.error(f"Server Error: {str(e)}")
        return jsonify({"success": False, "error": "Internal Server Error"}), 500
