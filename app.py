import streamlit as st
import json
from collections import defaultdict

from db import Session, StudyPlan, Student
from planner import generate_study_plan


# ---------------- Page Config ----------------
st.set_page_config(page_title="AI ERP Study Planner", layout="centered")
st.title("🎓 AI-Powered ERP Study Planner")


# ---------------- Session State ----------------
if "plan_generated" not in st.session_state:
    st.session_state.plan_generated = False


# ---------------- DB Session ----------------
session = Session()


# ---------------- Student ID Input ----------------
student_id = st.text_input("Student ID")

student_name = None
student_valid = False

if student_id:
    student = session.query(Student).filter_by(id=student_id).first()
    if student:
        student_name = student.name
        student_valid = True
        st.success(f"Welcome, {student_name} 👋")
    else:
        st.warning("❌ Student ID not found!")


# ---------------- Subjects ----------------
all_subjects = [
    "DBMS",
    "Operating Systems",
    "Machine Learning",
    "AI",
    "Data Science"
]

selected_subjects = st.multiselect("Enrolled Subjects", all_subjects)
hours_per_day = st.slider("Daily Available Study Hours", 1, 10, 3)


# ---------------- Exam Dates ----------------
st.subheader("📅 Exam Dates")
exams = {}
for sub in selected_subjects:
    exams[sub] = st.date_input(
        f"{sub} Exam Date",
        key=f"exam_{sub}"
    ).strftime("%Y-%m-%d")


# ---------------- Performance ----------------
st.subheader("📊 Past Performance (%)")
performance = {}
for sub in selected_subjects:
    performance[sub] = st.slider(
        f"{sub} Marks (%)",
        0, 100, 60,
        key=f"marks_{sub}"
    )


# ---------------- Attendance ----------------
st.subheader("📈 Attendance (%)")
attendance = {}
for sub in selected_subjects:
    attendance[sub] = st.slider(
        f"{sub} Attendance (%)",
        0, 100, 80,
        key=f"attendance_{sub}"
    )


# ---------------- Student Subject Data ----------------
student_subjects = {
    sub: {
        "marks": performance[sub],
        "attendance": attendance[sub]
    }
    for sub in selected_subjects
}


# ---------------- Generate Study Plan ----------------
if st.button("🚀 Generate Study Plan", disabled=not student_valid):

    plan = generate_study_plan(student_subjects, exams, hours_per_day)

    # Remove old plan (optional but recommended)
    session.query(StudyPlan).filter_by(student_id=student_id).delete()

    for p in plan:
        session.add(
            StudyPlan(
                student_id=student_id,
                date=p["date"],
                subject=p["subject"],
                topic=p["topic"],
                duration=p["duration"],
                resources=json.dumps(p.get("resources", {}))
            )
        )

    session.commit()
    st.session_state.plan_generated = True
    st.success(f"🎉 Study Plan Generated Successfully for {student_name}!")


# ---------------- Display Study Plan ----------------
if student_valid and st.session_state.plan_generated:

    st.subheader(f"📖 Study Plan for {student_name}")

    plans = session.query(StudyPlan).filter_by(
        student_id=student_id
    ).all()

    if not plans:
        st.info("No study plan found yet.")
    else:
        plan_by_date = defaultdict(list)
        for p in plans:
            plan_by_date[p.date].append(p)

        for date, tasks in sorted(plan_by_date.items()):
            st.markdown(f"### 📅 {date}")

            for t in tasks:

                # ---------- Safe resource parsing ----------
                try:
                    resources = json.loads(t.resources) if t.resources else {}
                    if not isinstance(resources, dict):
                        resources = {}
                except Exception:
                    resources = {}

                docs_url = resources.get("docs")
                youtube_url = resources.get("youtube")

                st.markdown(
                    f"""
                    📘 **{t.subject}**  
                    📝 {t.topic}  
                    ⏱ {t.duration} mins  
                    """
                )

                col1, col2 = st.columns(2)
                with col1:
                    if docs_url:
                        st.link_button("📄 Docs", docs_url)

                with col2:
                    if youtube_url:
                        st.link_button("▶️ YouTube", youtube_url)

            st.markdown("---")


# ---------------- Close Session ----------------
session.close()
