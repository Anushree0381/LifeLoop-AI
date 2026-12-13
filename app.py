
import streamlit as st
import json
from google import genai

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="LifeLoop AI",
    page_icon="💜",
    layout="wide"
)

# ---------------- STYLING ----------------

st.markdown("""
<style>
.stApp {
    background-color: #F7F5FF;
}

h1, h2, h3, p, label {
    color: #302B50;
}

.stButton button {
    background-color: #8172C5;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px 24px;
}

.stButton button:hover {
    background-color: #6555A8;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.title("💜 LifeLoop AI")

st.subheader(
    "Your thoughts. Organized. Your life. Simplified."
)

st.write(
    "Turn your scattered thoughts into clear "
    "and achievable action plans."
)

st.divider()


# ---------------- BRAIN DUMP ----------------

st.header("🧠 Brain Dump")

st.write(
    "Write everything on your mind. "
    "Our AI will help organize it."
)

thoughts = st.text_area(
    "Your thoughts",
    placeholder="Example: I have assignments tomorrow, "
                "an exam next week and need to update my resume...",
    height=180
)

category = st.selectbox(
    "Choose your situation",
    [
        "College and Studies",
        "Personal Life",
        "Career and Goals",
        "Daily Responsibilities",
        "Everything at Once"
    ]
)

priority = st.selectbox(
    "How urgent does everything feel?",
    ["Low", "Medium", "High"]
)


# ---------------- AI ANALYSIS ----------------

if st.button("✨ Organize My Thoughts"):

    if not thoughts.strip():
        st.warning("Please enter your thoughts first.")

    else:

        try:
            api_key = st.secrets["GEMINI_API_KEY"]

            client = genai.Client(api_key=api_key)

            prompt = f"""
            You are LifeLoop AI, a personal productivity assistant.

            Analyze the user's unorganized thoughts.

            User thoughts: {thoughts}

            Situation: {category}

            Overall urgency: {priority}

            Identify individual tasks and organize them.

            Give realistic priorities and deadlines.
            Never invent an exact deadline if the user
            has not provided one. Use "Not specified".

            Suggest small, practical steps for each task.

            Keep the output friendly and useful.
            """

            response_schema = {
                "type": "OBJECT",
                "properties": {
                    "summary": {
                        "type": "STRING"
                    },
                    "tasks": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "title": {
                                    "type": "STRING"
                                },
                                "category": {
                                    "type": "STRING"
                                },
                                "priority": {
                                    "type": "STRING"
                                },
                                "deadline": {
                                    "type": "STRING"
                                },
                                "reason": {
                                    "type": "STRING"
                                },
                                "steps": {
                                    "type": "ARRAY",
                                    "items": {
                                        "type": "STRING"
                                    }
                                }
                            },
                            "required": [
                                "title",
                                "category",
                                "priority",
                                "deadline",
                                "reason",
                                "steps"
                            ]
                        }
                    }
                },
                "required": ["summary", "tasks"]
            }

            with st.spinner(
                "🧠 LifeLoop AI is organizing your thoughts..."
            ):

                result = client.models.generate_content(
                    model="gemini-4-hydrogen",
                    contents=prompt,
                    config={
                        "response_mime_type": "application/json",
                        "response_schema": response_schema
                    }
                )

                data = json.loads(result.text)

            st.success("Your thoughts have been organized!")

            # AI SUMMARY

            st.header("✨ Your AI Summary")

            st.write(data["summary"])

            # EXTRACTED TASKS

            st.header("📋 Your Personalized Action Plan")

            for index, task in enumerate(data["tasks"], 1):

                with st.expander(
                    f"{index}. {task['title']}",
                    expanded=True
                ):

                    st.write(
                        f"**Category:** {task['category']}"
                    )

                    st.write(
                        f"**Priority:** {task['priority']}"
                    )

                    st.write(
                        f"**Deadline:** {task['deadline']}"
                    )

                    st.write(
                        f"**Why it matters:** {task['reason']}"
                    )

                    st.write("**Suggested steps:**")

                    for step in task["steps"]:
                        st.write(f"☐ {step}")

        except KeyError:
            st.error(
                "API key not found. Check your secrets.toml file."
            )

        except Exception as e:
            st.error(
                "Something went wrong while connecting to Gemini."
            )
            st.caption(f"Technical details: {str(e)}")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "LifeLoop AI 💜 | Think clearly. Live intentionally."
)
