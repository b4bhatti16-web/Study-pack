
import os
import streamlit as st
from dotenv import load_dotenv
from workflow import run_study_workflow

load_dotenv()

st.set_page_config(
    page_title="AI Study Pack Generator",
    page_icon="📚",
    layout="wide"
)


def get_api_key():
    """Read API key from Streamlit Cloud secrets or local environment."""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""

    return key or os.getenv("GROQ_API_KEY", "")


st.title("📚 AI Study Pack Generator")
st.write(
    "Your personalized AI learning assistant. "
    "Plan, learn, practice, assess and improve."
)

with st.sidebar:
    st.header("AI Configuration")

    api_key = st.text_input(
        "Groq API Key",
        value=get_api_key(),
        type="password"
    )

    model = st.text_input(
        "Groq Model",
        value=os.getenv(
            "GROQ_MODEL",
            "llama-3.3-70b-versatile"
        )
    )

    st.caption("Keep your API key private.")

st.header("1. Learner Profile")

col1, col2 = st.columns(2)

with col1:
    subject = st.text_input(
        "Subject / Skill",
        placeholder="e.g. Electrical Engineering, IELTS, Python"
    )

    level = st.selectbox(
        "Current Knowledge Level",
        ["Beginner", "Intermediate", "Advanced"]
    )

    duration = st.selectbox(
        "Study Duration",
        ["7 Days", "15 Days", "30 Days",
         "45 Days", "60 Days", "90 Days", "6 Months"]
    )

with col2:
    study_hours = st.number_input(
        "Available Study Hours Per Day",
        min_value=0.5,
        max_value=12.0,
        value=2.0,
        step=0.5
    )

    language = st.selectbox(
        "Study Pack Language",
        ["English", "Simple English", "Urdu"]
    )

    goal = st.text_area(
        "Learning Goals",
        placeholder="What do you want to achieve?"
    )

st.header("2. Select Study Pack Contents")

sections = st.multiselect(
    "Choose learning materials",
    [
        "Learning Objectives",
        "Study Roadmap",
        "Detailed Study Notes",
        "Definitions and Terminology",
        "Formulas and Examples",
        "Practical Exercises",
        "MCQs",
        "Short and Long Questions",
        "Flashcards",
        "Study Timetable",
        "Learning Resources"
    ],
    default=[
        "Learning Objectives",
        "Study Roadmap",
        "Detailed Study Notes",
        "Practical Exercises",
        "MCQs",
        "Flashcards",
        "Study Timetable"
    ]
)

st.divider()

if st.button(
    "🚀 Generate My AI Study Pack",
    type="primary",
    use_container_width=True
):

    if not api_key:
        st.error("Please provide your Groq API key.")

    elif not subject.strip():
        st.error("Please enter a subject or skill.")

    elif not sections:
        st.error("Please select at least one study-pack section.")

    else:

        profile = {
            "subject": subject.strip(),
            "level": level,
            "duration": duration,
            "study_hours": study_hours,
            "language": language,
            "goal": goal,
            "sections": sections
        }

        progress = st.progress(0)
        status = st.empty()

        def update_progress(stage, percentage):
            progress.progress(percentage)
            status.info(stage)

        try:
            with st.spinner("AI agents are working..."):

                result = run_study_workflow(
                    api_key=api_key,
                    model=model,
                    profile=profile,
                    progress_callback=update_progress
                )

            st.session_state["study_result"] = result
            st.session_state["study_profile"] = profile

            progress.progress(100)
            status.success("Study pack generated successfully!")

        except Exception as error:
            st.error(f"Workflow error: {error}")

if st.session_state.get("study_result"):

    st.divider()
    st.header("3. Generated Study Pack")

    result = st.session_state["study_result"]

    for name, output in result["stages"].items():

        with st.expander(name, expanded=(name == "Final Study Pack")):
            st.markdown(output)

    st.download_button(
        label="⬇️ Download Final Study Pack",
        data=result["final_pack"],
        file_name="AI_Study_Pack.md",
        mime="text/markdown",
        use_container_width=True
    )

st.divider()
st.caption("Powered by Python, Streamlit and Groq AI.")
