
import streamlit as st
import sqlite3
from pathlib import Path
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="Analytics | LifeLoop AI",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Productivity Analytics")
st.write("Understand your productivity and track your progress.")

# Load database
conn = sqlite3.connect(Path(__file__).resolve().parents[1] / "lifeloop.db")

df = pd.read_sql_query(
    "SELECT * FROM tasks",
    conn
)

conn.close()

if df.empty:
    st.info("No tasks available yet. Add tasks in Task Manager to see your analytics!")
    st.stop()

# Prepare data
df["deadline"] = pd.to_datetime(df["deadline"], errors="coerce")
df["completed"] = df["completed"].astype(int)

today = pd.Timestamp(date.today())
week_start = today - pd.Timedelta(days=today.weekday())

total = len(df)
completed = int(df["completed"].sum())
pending = total - completed

overdue = int(
    ((df["completed"] == 0) & (df["deadline"] < today)).sum()
)

productivity_score = round((completed / total) * 100) if total else 0

# Main metrics
st.subheader("Your Productivity Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Tasks", total)
c2.metric("Completed", completed)
c3.metric("Pending", pending)
c4.metric("Overdue", overdue)

st.divider()

# Productivity score
st.subheader("⭐ Productivity Score")

st.progress(productivity_score / 100)
st.metric("Completion Rate", f"{productivity_score}%")

if productivity_score >= 80:
    st.success("Excellent progress! Keep it up!")
elif productivity_score >= 50:
    st.info("Good work! You're making progress.")
else:
    st.warning("Let's focus on completing a few more tasks.")

st.divider()

# Category breakdown
st.subheader("📁 Category-wise Task Breakdown")

category_data = (
    df.groupby("category")
    .size()
    .reset_index(name="Tasks")
)

st.bar_chart(
    category_data.set_index("category")
)

st.divider()

# Weekly overview
st.subheader("📅 Weekly Task Overview")

weekly_df = df[
    (df["completed"] == 1) &
    (df["deadline"] >= week_start) &
    (df["deadline"] <= today)
]

daily_counts = (
    weekly_df.groupby(
        weekly_df["deadline"].dt.day_name()
    )
    .size()
)

days = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]

weekly_chart = pd.DataFrame({
    "Day": days,
    "Completed Tasks": [
        int(daily_counts.get(day, 0)) for day in days
    ]
})

st.bar_chart(
    weekly_chart.set_index("Day")
)

st.divider()

# Weekly summary
st.subheader("📝 Weekly Summary")

st.write(f"Tasks completed this week: **{len(weekly_df)}**")
st.write(f"Tasks still pending: **{pending}**")
st.write(f"Tasks currently overdue: **{overdue}**")

if len(weekly_df) > 0:
    st.success(
        f"You completed {len(weekly_df)} tasks this week. Great job!"
    )
else:
    st.info("Your weekly progress will appear here as you complete tasks.")
