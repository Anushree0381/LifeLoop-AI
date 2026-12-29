
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date, datetime

# Page configuration
st.set_page_config(
    page_title="Daily Planner | LifeLoop AI",
    page_icon="📅",
    layout="wide"
)

# Database path
DB_PATH = Path(__file__).resolve().parents[1] / "lifeloop.db"


# Retrieve pending tasks
def get_pending_tasks():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, category, priority, deadline
        FROM tasks
        WHERE completed = 0
        ORDER BY id DESC
    """)

    tasks = cursor.fetchall()
    conn.close()

    return tasks


# Page heading
st.title("📅 AI Daily Planner")
st.write(
    "Turn your pending tasks into a realistic daily schedule "
    "with help from Gemini AI."
)

st.divider()

# Get tasks
tasks = get_pending_tasks()

if not tasks:
    st.success("You have no pending tasks. Great work!")
    st.stop()

# Display pending tasks
st.subheader("Your Pending Tasks")

for task in tasks:
    task_id, title, category, priority, deadline = task

    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.caption(
            f"Category: {category or 'Uncategorized'} | "
            f"Priority: {priority or 'Not set'}"
        )
        st.write(f"Deadline: {deadline or 'Not specified'}")

st.divider()

# Daily availability
st.subheader("Set Your Available Hours")

col1, col2 = st.columns(2)

with col1:
    start_time = st.time_input(
        "When can you start?",
        value=datetime.strptime("09:00", "%H:%M").time()
    )

with col2:
    end_time = st.time_input(
        "When should you finish?",
        value=datetime.strptime("18:00", "%H:%M").time()
    )

if start_time >= end_time:
    st.error("Your finishing time must be later than your starting time.")
    st.stop()

# Generate schedule
if st.button("Generate My Daily Plan", type="primary"):

    from google import genai

    task_details = []

    for task in tasks:
        task_id, title, category, priority, deadline = task

        task_details.append({
            "title": title,
            "category": category or "Uncategorized",
            "priority": priority or "Not set",
            "deadline": deadline or "Not specified"
        })

    prompt = f"""
    You are an intelligent daily productivity planner.

    Create a realistic daily schedule using ONLY these tasks:

    {task_details}

    Available time:
    Start: {start_time}
    Finish: {end_time}

    Instructions:
    1. Prioritize overdue tasks and tasks due today.
    2. Give high-priority tasks preference.
    3. Consider upcoming deadlines.
    4. Allocate realistic time to each task.
    5. Include short breaks.
    6. Do not schedule tasks outside the available hours.
    7. Do not invent deadlines.
    8. Do not invent additional tasks.
    9. If all tasks cannot fit, clearly identify tasks
       that should be carried forward.
    10. Present the result in a clear chronological timetable.

    Include a short explanation of the scheduling priorities.
    """

    try:
        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        with st.spinner("Gemini is organizing your day..."):

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

        st.session_state.daily_plan = response.text

    except Exception as e:
        st.error(f"Unable to generate your plan: {e}")


# Display generated plan
if "daily_plan" in st.session_state:

    st.divider()
    st.subheader("Your AI-Generated Daily Schedule")

    st.markdown(st.session_state.daily_plan)

    st.info(
        "Review this schedule and make sure it fits your actual commitments."
    )

    if st.button("Accept This Daily Plan"):
        st.session_state.accepted_daily_plan = (
            st.session_state.daily_plan
        )
        st.success("Your daily plan has been accepted!")
