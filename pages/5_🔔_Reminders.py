
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date, timedelta

st.set_page_config(page_title="Smart Reminders | LifeLoop AI", page_icon="🔔", layout="wide")

# Database connection
DB_PATH = Path(__file__).resolve().parents[1] / "lifeloop.db"

def get_tasks():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, title, category, priority, deadline, completed
        FROM tasks
        ORDER BY id DESC
    """)
    tasks = cursor.fetchall()
    conn.close()
    return tasks

def mark_completed(task_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,)
    )
    conn.commit()
    conn.close()

# Page heading
st.title("🔔 Smart Reminders")
st.write("Stay on top of your deadlines and never miss an important task!")

tasks = get_tasks()
today = date.today()
upcoming_limit = today + timedelta(days=7)

overdue = []
due_today = []
upcoming = []
high_priority = []

for task in tasks:
    task_id, title, category, priority, deadline, completed = task

    if completed:
        continue

    if priority == "High":
        high_priority.append(task)

    if deadline:
        try:
            due_date = date.fromisoformat(str(deadline)[:10])

            if due_date < today:
                overdue.append(task)
            elif due_date == today:
                due_today.append(task)
            elif today < due_date <= upcoming_limit:
                upcoming.append(task)

        except ValueError:
            pass

# Summary metrics
st.subheader("📊 Reminder Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("🚨 Overdue", len(overdue))
col2.metric("📅 Due Today", len(due_today))
col3.metric("⏳ Next 7 Days", len(upcoming))
col4.metric("🔥 High Priority", len(high_priority))

st.divider()

# Reminder filters
st.subheader("📌 Your Reminders")

filter_option = st.selectbox(
    "Choose reminder category",
    ["All Reminders", "Overdue", "Due Today", "Upcoming", "High Priority"]
)

if filter_option == "Overdue":
    selected_tasks = overdue
elif filter_option == "Due Today":
    selected_tasks = due_today
elif filter_option == "Upcoming":
    selected_tasks = upcoming
elif filter_option == "High Priority":
    selected_tasks = high_priority
else:
    selected_tasks = list({
        task[0]: task
        for task in overdue + due_today + upcoming + high_priority
    }.values())

# Sort reminders by deadline
selected_tasks.sort(
    key=lambda task: str(task[4]) if task[4] else "9999-12-31"
)

if not selected_tasks:
    st.success("🎉 No reminders in this category. You're all caught up!")
else:
    for task in selected_tasks:
        task_id, title, category, priority, deadline, completed = task

        if task in overdue:
            status = "🚨 OVERDUE"
        elif task in due_today:
            status = "📅 DUE TODAY"
        elif task in upcoming:
            status = "⏳ UPCOMING"
        else:
            status = "🔥 HIGH PRIORITY"

        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"**{title}**")
                st.caption(
                    f"{category or 'Uncategorized'} | "
                    f"Priority: {priority or 'Not set'}"
                )
                st.write(f"**Deadline:** {deadline or 'Not specified'}")
                st.write(status)

            with col2:
                if st.button("✅ Mark Done", key=f"done_{task_id}"):
                    mark_completed(task_id)
                    st.rerun()

st.divider()

# Daily productivity message
st.subheader("💡 Daily Reminder")

if overdue:
    st.warning("You have overdue tasks. Try completing one before starting something new!")
elif due_today:
    st.info("You have tasks due today. Give them priority!")
elif upcoming:
    st.info("Some deadlines are approaching. Plan your work in advance!")
else:
    st.success("You're on track! Keep maintaining your productivity.")

st.caption("LifeLoop AI | Smart Reminders Centre")
