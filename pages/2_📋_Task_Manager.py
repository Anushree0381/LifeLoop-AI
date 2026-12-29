
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date

st.set_page_config(
    page_title="Task Manager | LifeLoop AI",
    page_icon="📋",
    layout="wide"
)

# Database
def get_connection():
    return sqlite3.connect(Path(__file__).resolve().parents[1] / "lifeloop.db")

def create_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT,
            priority TEXT,
            deadline TEXT,
            completed INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

create_table()

st.title("📋 Smart Task Manager")
st.write("Organise your tasks and stay productive.")

# Add task
st.subheader("➕ Add a New Task")

with st.form("add_task_form"):
    title = st.text_input("Task name")

    col1, col2 = st.columns(2)

    with col1:
        category = st.selectbox(
            "Category",
            ["College", "Personal", "Project", "Coding", "Other"]
        )

    with col2:
        priority = st.selectbox(
            "Priority",
            ["High", "Medium", "Low"]
        )

    deadline = st.date_input("Deadline", value=date.today())

    submitted = st.form_submit_button("Add Task")

    if submitted:
        if title.strip():
            conn = get_connection()
            conn.execute("""
                INSERT INTO tasks
                (title, category, priority, deadline)
                VALUES (?, ?, ?, ?)
            """, (title.strip(), category, priority, str(deadline)))
            conn.commit()
            conn.close()
            st.success("Task added successfully!")
            st.rerun()
        else:
            st.warning("Please enter a task name.")

st.divider()

# Load tasks
conn = get_connection()
tasks = conn.execute(
    "SELECT * FROM tasks ORDER BY id DESC"
).fetchall()
conn.close()

# Dashboard metrics
total = len(tasks)
completed = sum(task[5] for task in tasks)
pending = total - completed

overdue = sum(
    1 for task in tasks
    if not task[5] and task[4] and date.fromisoformat(task[4]) < date.today()
)

st.subheader("📊 Task Overview")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Tasks", total)
c2.metric("Completed", completed)
c3.metric("Pending", pending)
c4.metric("Overdue", overdue)

if total:
    st.progress(completed / total)

st.divider()

# Search and filters
st.subheader("🔍 Find Your Tasks")

search = st.text_input("Search by task name", placeholder="Type a task name...")

f1, f2, f3 = st.columns(3)

with f1:
    category_filter = st.selectbox(
        "Category",
        ["All", "College", "Personal", "Project", "Coding", "Other"]
    )

with f2:
    priority_filter = st.selectbox(
        "Priority",
        ["All", "High", "Medium", "Low"]
    )

with f3:
    status_filter = st.selectbox(
        "Status",
        ["All", "Pending", "Completed", "Overdue"]
    )

# Filter tasks
filtered_tasks = []

for task in tasks:
    task_id, title, category, priority, deadline, is_completed = task

    is_overdue = (
        not is_completed
        and deadline
        and date.fromisoformat(deadline) < date.today()
    )

    if search.lower() not in title.lower():
        continue

    if category_filter != "All" and category != category_filter:
        continue

    if priority_filter != "All" and priority != priority_filter:
        continue

    if status_filter == "Pending" and is_completed:
        continue

    if status_filter == "Completed" and not is_completed:
        continue

    if status_filter == "Overdue" and not is_overdue:
        continue

    filtered_tasks.append(task)

st.divider()
st.subheader("📝 Your Tasks")

if not filtered_tasks:
    st.info("No matching tasks found.")
else:
    for task in filtered_tasks:
        task_id, title, category, priority, deadline, is_completed = task

        is_overdue = (
            not is_completed
            and deadline
            and date.fromisoformat(deadline) < date.today()
        )

        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"**{title}**")
                st.caption(
                    f"{category} | {priority} Priority | Deadline: {deadline}"
                )

                if is_completed:
                    st.success("✅ Completed")
                elif is_overdue:
                    st.error("⏰ Overdue")
                else:
                    st.warning("🕒 Pending")

            with col2:
                if not is_completed:
                    if st.button("Mark Done", key=f"done_{task_id}"):
                        conn = get_connection()
                        conn.execute(
                            "UPDATE tasks SET completed = 1 WHERE id = ?",
                            (task_id,)
                        )
                        conn.commit()
                        conn.close()
                        st.rerun()
                else:
                    if st.button("Undo", key=f"undo_{task_id}"):
                        conn = get_connection()
                        conn.execute(
                            "UPDATE tasks SET completed = 0 WHERE id = ?",
                            (task_id,)
                        )
                        conn.commit()
                        conn.close()
                        st.rerun()

                if st.button("Delete", key=f"delete_{task_id}"):
                    conn = get_connection()
                    conn.execute(
                        "DELETE FROM tasks WHERE id = ?",
                        (task_id,)
                    )
                    conn.commit()
                    conn.close()
                    st.rerun()
