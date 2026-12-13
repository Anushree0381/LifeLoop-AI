
import streamlit as st
import sqlite3
from datetime import date

st.set_page_config(
    page_title="Task Manager | LifeLoop AI",
    page_icon="📋",
    layout="wide"
)

# Database connection
def get_connection():
    return sqlite3.connect("lifeloop.db")

# Create tasks table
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
st.write("Organise your tasks, track progress, and stay productive.")

# Add a new task
st.subheader("➕ Add a New Task")

with st.form("add_task_form"):
    title = st.text_input("Task name", placeholder="e.g. Complete DSA assignment")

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
            conn.execute(
                """INSERT INTO tasks
                (title, category, priority, deadline)
                VALUES (?, ?, ?, ?)""",
                (title.strip(), category, priority, str(deadline))
            )
            conn.commit()
            conn.close()
            st.success("Task added successfully!")
            st.rerun()
        else:
            st.warning("Please enter a task name.")

st.divider()

# Display tasks
st.subheader("📝 Your Tasks")

conn = get_connection()
tasks = conn.execute(
    "SELECT * FROM tasks ORDER BY id DESC"
).fetchall()
conn.close()

if not tasks:
    st.info("No tasks yet. Add your first task above!")
else:
    total = len(tasks)
    completed = sum(task[5] for task in tasks)
    pending = total - completed

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Tasks", total)
    col2.metric("Completed", completed)
    col3.metric("Pending", pending)

    st.progress(completed / total if total else 0)

    for task in tasks:
        task_id, title, category, priority, deadline, is_completed = task

        with st.container(border=True):
            col1, col2 = st.columns([4, 1])

            with col1:
                st.markdown(f"**{title}**")
                st.caption(
                    f"{category} | {priority} Priority | Deadline: {deadline}"
                )

                if is_completed:
                    st.success("Completed")
                else:
                    st.warning("Pending")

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
