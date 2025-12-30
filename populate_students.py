from db import session, Student

students_to_add = [
    {"id": 1, "name": "Kashish"},
    {"id": 2, "name": "Rahul"}
]

for s in students_to_add:
    exists = session.query(Student).filter_by(id=s["id"]).first()
    if not exists:
        student = Student(id=s["id"], name=s["name"])
        session.add(student)

session.commit()
