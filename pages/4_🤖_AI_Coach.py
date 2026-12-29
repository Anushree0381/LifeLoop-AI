
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date, timedelta

st.set_page_config(
    page_title="AI Productivity Coach | LifeLoop AI",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Productivity Coach")
st.write("Your personal assistant for smarter planning and productivity.")

# Connect to database
def get_tasks():
    conn = sqlite3.connect(Path(__file__).resolve().parents[1] / "lifeloop.db")
    tasks = conn.execute("""
        SELECT id, title, category, priority, deadline, completed
        FROM tasks
    """).fetchall()
    conn.close()
    return tasks

tasks = get_tasks()
today = date.today()

if not tasks:
    st.info("You don't have any tasks yet. Add tasks in Task Manager first!")
    st.stop()

# Analyse tasks
total = len(tasks)
completed = sum(task[5] for task in tasks)
pending_tasks = [task for task in tasks if not task[5]]

overdue_tasks = [
    task for task in pending_tasks
    if task[4] and date.fromisoformat(task[4]) < today
]

today_tasks = [
    task for task in pending_tasks
    if task[4] and date.fromisoformat(task[4]) == today
]

high_priority = [
    task for task in pending_tasks
    if task[3] == "High"
]

# Dashboard
st.subheader("📊 Your Current Status")

c1, c2, c3 = st.columns(3)

c1.metric("Total Tasks", total)
c2.metric("Completed", completed)
c3.metric("Pending", len(pending_tasks))

st.divider()

# Productivity score
score = round((completed / total) * 100)

st.subheader("⭐ Your Productivity Score")
st.progress(score / 100)
st.write(f"**{score}% task completion rate**")

# Daily recommendations
st.divider()
st.subheader("🎯 Your Smart Recommendations")

if overdue_tasks:
    st.error(
        f"You have {len(overdue_tasks)} overdue task(s). "
        "Try completing these first."
    )

if today_tasks:
    st.warning(
        f"You have {len(today_tasks)} task(s) due today. "
        "Make time for them."
    )

if high_priority:
    st.info(
        f"You have {len(high_priority)} high-priority pending task(s). "
        "Give them attention."
    )

if not overdue_tasks and not today_tasks and not high_priority:
    st.success(
        "You're doing well! Continue working through your pending tasks."
    )

# Priority planner
st.divider()
st.subheader("📝 Your Recommended Task Plan")

def priority_rank(task):
    priority_order = {"High": 0, "Medium": 1, "Low": 2}

    deadline = (
        date.fromisoformat(task[4])
        if task[4] else date.max
    )

    return (
        0 if deadline < today else 1,
        priority_order.get(task[3], 3),
        deadline
    )

recommended_tasks = sorted(
    pending_tasks,
    key=priority_rank
)

if recommended_tasks:
    for index, task in enumerate(recommended_tasks, start=1):
        task_id, title, category, priority, deadline, completed_status = task

        with st.container(border=True):
            st.markdown(f"**{index}. {title}**")
            st.caption(
                f"{category} | {priority} Priority | "
                f"Deadline: {deadline or 'Not set'}"
            )

            if deadline:
                task_date = date.fromisoformat(deadline)

                if task_date < today:
                    st.error("Overdue — complete as soon as possible")
                elif task_date == today:
                    st.warning("Due today")
                else:
                    st.success("Upcoming task")
            else:
                st.info("No deadline assigned")
else:
    st.success("Amazing! All your tasks are completed.")

# Daily coaching tips
st.divider()
st.subheader("💡 Your Productivity Tips")

tips = [
    "Break large assignments into smaller achievable tasks.",
    "Start with your most important task instead of multitasking.",
    "Take short breaks between focused study sessions.",
    "Set realistic deadlines and avoid unnecessary procrastination.",
    "Review your pending tasks at the beginning of each day."
]

tip_index = today.toordinal() % len(tips)

st.info(tips[tip_index])

# Refresh
if st.button("🔄 Refresh My Insights"):
    st.rerun()


# =====================================
# GEMINI AI PRODUCTIVITY CHATBOT
# =====================================

from google import genai

st.divider()
st.subheader("💬 Chat with Your AI Coach")

st.write(
    "Ask me about your tasks, deadlines, priorities "
    "or daily productivity!"
)

# Create Gemini client
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# Prepare task context
task_context = "\n".join([
    f"Task: {task[1]}, Category: {task[2]}, "
    f"Priority: {task[3]}, Deadline: {task[4]}, "
    f"Completed: {'Yes' if task[5] else 'No'}"
    for task in tasks
])

# Chat history
if "coach_messages" not in st.session_state:
    st.session_state.coach_messages = [
        {
            "role": "assistant",
            "content": "Hi! 👋 I'm your LifeLoop AI Coach. "
                       "How can I help you become more productive today?"
        }
    ]

# Display chat history
for message in st.session_state.coach_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
user_prompt = st.chat_input("Ask your AI productivity coach...")

if user_prompt:

    st.session_state.coach_messages.append({
        "role": "user",
        "content": user_prompt
    })

    with st.chat_message("user"):
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Your AI Coach is thinking..."):

            try:
                prompt = f"""
                You are LifeLoop AI, a friendly and intelligent
                productivity coach for a college student.

                Help the user with task planning, productivity,
                time management, prioritization and motivation.

                Here are the user's current tasks:

                {task_context}

                User's question:
                {user_prompt}

                Give practical, personalized and easy-to-follow advice.
                Keep responses clear and concise.
                """

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                answer = response.text

                st.markdown(answer)

                st.session_state.coach_messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Gemini error: {e}")

# Clear chat
if st.button("🗑️ Clear Chat"):
    st.session_state.coach_messages = []
    st.rerun()
