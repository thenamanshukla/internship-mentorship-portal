from app import app
from extensions import db
from models import User, Student, Company, Mentor, Internship, Skill
import bcrypt
from datetime import datetime, timedelta

def seed_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

        hashed_password = bcrypt.hashpw('password123'.encode(), bcrypt.gensalt()).decode()

        user1 = User(email='student@test.com', password=hashed_password, role='student')
        user2 = User(email='company@test.com', password=hashed_password, role='company')
        user3 = User(email='mentor@test.com', password=hashed_password, role='mentor')
        db.session.add_all([user1, user2, user3])
        db.session.flush()

        student1 = Student(user_id=user1.user_id, name='Alex Kumar', branch='Computer Science', cgpa=8.5, resume='http://example.com/resume.pdf')
        db.session.add(student1)

        company1 = Company(company_name='Tech Solutions Inc', industry='Software', location='San Francisco')
        company2 = Company(company_name='DataCorp', industry='Data Analytics', location='New York')
        db.session.add_all([company1, company2])
        db.session.flush()

        mentor1 = Mentor(name='Dr. Sarah Johnson', organization='Tech Corp', role='Senior Engineer', field='Software Engineering', skills='Python, Java, Cloud', bio='15 years in software development', rating=4.8, sessions_count=45, mentees_count=12)
        mentor2 = Mentor(name='Michael Chen', organization='DataFlow Inc', role='Data Scientist', field='Data Science', skills='Machine Learning, Python, SQL', bio='Expert in ML and AI', rating=4.9, sessions_count=38, mentees_count=10)
        db.session.add_all([mentor1, mentor2])

        deadline1 = datetime.now() + timedelta(days=30)
        deadline2 = datetime.now() + timedelta(days=45)

        internship1 = Internship(company_id=company1.company_id, title='Software Engineering Intern', role='Engineering', duration='3 months', stipend='$25000', deadline=deadline1.date(), experience_required=0)
        internship2 = Internship(company_id=company2.company_id, title='Data Science Intern', role='Analytics', duration='3 months', stipend='$22000', deadline=deadline2.date(), experience_required=0)
        internship3 = Internship(company_id=company1.company_id, title='Product Design Intern', role='Design', duration='4 months', stipend='$20000', deadline=deadline1.date(), experience_required=0)
        db.session.add_all([internship1, internship2, internship3])

        skills = [
            Skill(skill_name='Python', skill_category='Programming'),
            Skill(skill_name='JavaScript', skill_category='Programming'),
            Skill(skill_name='React', skill_category='Framework'),
            Skill(skill_name='Machine Learning', skill_category='AI/ML'),
            Skill(skill_name='SQL', skill_category='Database')
        ]
        db.session.add_all(skills)

        db.session.commit()
        print('Database seeded successfully!')
        print('Test credentials:')
        print('Student: student@test.com / password123')
        print('Company: company@test.com / password123')
        print('Mentor: mentor@test.com / password123')

if __name__ == '__main__':
    seed_database()
