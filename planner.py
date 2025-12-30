from datetime import datetime, timedelta
from typing import List

# 🔥 SAFE Gemini import
try:
    from gemini_config import generate_topics
except Exception:
    generate_topics = None

# ---------------- Study Resources ----------------
STUDY_RESOURCES = {
    "DBMS": {
        "docs": "https://www.geeksforgeeks.org/dbms/",
        "youtube": "https://www.youtube.com/watch?v=4cWkVbC2bNE",
        "fallback_topics": ["Normalization", "Indexing", "Transactions"]
    },
    "Machine Learning": {
        "docs": "https://www.geeksforgeeks.org/machine-learning/",
        "youtube": "https://www.youtube.com/watch?v=GwIo3gDZCVQ",
        "fallback_topics": ["Linear Regression", "Overfitting", "Gradient Descent"]
    },
    "Operating Systems": {
        "docs": "https://www.geeksforgeeks.org/operating-systems/",
        "youtube": "https://www.youtube.com/watch?v=RozoeWzT7IM",
        "fallback_topics": ["Process Scheduling", "Deadlocks", "Memory Management"]
    },
    "Data Science": {
        "docs": "https://www.w3schools.com/datascience/",
        "youtube": "https://www.youtube.com/watch?v=-ETQ97mXXF0",
        "fallback_topics": ["Tableau", "SQL", "Excel", "Python", "EDA", "Prob & Stats", "Machine Learning"]
    },
    "AI": {
        "docs": "https://www.ibm.com/think/topics/artificial-intelligence",
        "youtube": "https://www.youtube.com/watch?v=oV74Najm6Nc",
        "fallback_topics": ["Machine Learning", "Deep Learning", "Generative AI", "LLMs"]
    }
}

# ---------------- Backlog Detection ----------------
def detect_backlogs(student_subjects: dict) -> List[str]:
    return [
        subject
        for subject, info in student_subjects.items()
        if info.get("marks", 0) < 40 or info.get("attendance", 100) < 75
    ]

# ---------------- Safe Topic Generator ----------------
def get_topics(subject: str) -> List[str]:
    if generate_topics:
        try:
            topics = generate_topics(subject)
            if isinstance(topics, list) and topics:
                return topics
        except Exception:
            pass
    return STUDY_RESOURCES.get(subject, {}).get("fallback_topics", [])

# ---------------- Study Plan Generator ----------------
def generate_study_plan(student_subjects: dict, exams: dict, hours_per_day: int):
    plan = []
    today = datetime.today().date()
    backlog_subjects = detect_backlogs(student_subjects)

    # 1️⃣ Prepare all subject schedules individually
    subject_schedules = {}
    for subject, exam_date_str in exams.items():
        if subject not in STUDY_RESOURCES:
            continue
        exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d").date()
        total_days = (exam_date - today).days + 1
        if total_days <= 0:
            continue

        topics = get_topics(subject)
        if not topics:
            continue

        # Rotate topics across the available days
        subject_schedules[subject] = []
        for day in range(total_days):
            study_date = today + timedelta(days=day)
            topic = topics[day % len(topics)]
            subject_schedules[subject].append({
                "date": study_date,
                "subject": subject,
                "topic": topic,
                "is_backlog": subject in backlog_subjects,
                "resources": {
                    "docs": STUDY_RESOURCES[subject]["docs"],
                    "youtube": STUDY_RESOURCES[subject]["youtube"]
                }
            })

    # 2️⃣ Merge schedules by date
    merged_by_date = {}
    for subject, entries in subject_schedules.items():
        for e in entries:
            d = e["date"]
            if d not in merged_by_date:
                merged_by_date[d] = []
            merged_by_date[d].append(e)

    # 3️⃣ Assign time per subject per day
    for date in sorted(merged_by_date.keys()):
        subjects_today = merged_by_date[date]
        num_subjects = len(subjects_today)
        if num_subjects == 0:
            continue

        # Evenly divide daily hours among subjects
        base_minutes = hours_per_day * 60 // num_subjects

        for s in subjects_today:
            duration = base_minutes
            if s["is_backlog"]:
                duration = int(duration * 1.25)  # 25% extra for backlog
            s["duration"] = duration
            s["date"] = date.strftime("%Y-%m-%d")
            plan.append(s)

    # Sort final plan by date
    plan.sort(key=lambda x: x["date"])
    return plan
