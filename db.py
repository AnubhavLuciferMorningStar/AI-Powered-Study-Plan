from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import IntegrityError

# ---------------- Database Setup ----------------
engine = create_engine("sqlite:///study_plans.db")  # You can change this to your DB
Base = declarative_base()
Session = sessionmaker(bind=engine)

# ---------------- StudyPlan Table ----------------
class StudyPlan(Base):
    __tablename__ = "study_plans"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, nullable=False)
    date = Column(String, nullable=False)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    duration = Column(Integer, nullable=False)
    status = Column(String, default="pending")
    resources = Column(String, default="{}")  # JSON string to store docs & YouTube links

# ---------------- Student Table ----------------
class Student(Base):
    __tablename__ = "students"

    id = Column(String, primary_key=True)  # Student ID
    name = Column(String, nullable=False)
    # Optional fields for future: email, class, etc.
    # email = Column(String)
    # student_class = Column(String)

# ---------------- Create Tables ----------------
Base.metadata.create_all(engine)

# ---------------- Seed Students Safely ----------------
session = Session()

students_to_add = [
    {"id": "1", "name": "Kashish"},
    {"id": "2", "name": "Rahul"}
]

for s in students_to_add:
    # Check if student already exists
    exists = session.query(Student).filter_by(id=s["id"]).first()
    if not exists:
        session.add(Student(id=s["id"], name=s["name"]))

try:
    session.commit()
except IntegrityError:
    session.rollback()
    print("Some students already exist, skipped duplicates.")

# ---------------- Close Session ----------------
session.close()
