# pyright: reportMissingImports=false
import streamlit as st
from interview import generate_questions, evaluate_answer, generate_final_report
from resume_parser import extract_resume_text
import re

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="AI Interview Bot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 AI Interview Bot")
st.caption("Practice interviews with AI and get instant feedback")

# -----------------------------
# SESSION STATE
# -----------------------------
if "questions" not in st.session_state:
    st.session_state.questions = []

if "current_question" not in st.session_state:
    st.session_state.current_question = 0

if "answers" not in st.session_state:
    st.session_state.answers = []

if "evaluations" not in st.session_state:
    st.session_state.evaluations = []

if "started" not in st.session_state:
    st.session_state.started = False


# -----------------------------
# START SCREEN
# -----------------------------
if not st.session_state.started:

    st.subheader("Start Your Interview 🚀")

    name = st.text_input("Enter your name")

    role = st.selectbox(
        "Select role",
        [
            "Python Developer",
            "Data Scientist",
            "Machine Learning Engineer",
            "AI Engineer"
        ]
    )
    uploaded_resume = st.file_uploader(
    "Upload Resume (Optional)",
    type=["pdf"]
)

    if st.button("Start Interview"):

        if not name:
            st.warning("Please enter your name")

        else:

            with st.spinner("preparing your interviews..."):
                resume_text = ""
                if uploaded_resume is not None:
                    resume_text = extract_resume_text(uploaded_resume)
                questions = generate_questions(role, resume_text)
                if questions.startswith("ERROR"):
                      st.error(questions)
                      st.stop()
                questions =  [
                    re.sub(r"^\d+\.\s*", "", q) . strip()
                    for q in questions.split("\n")
                    if q.strip()
                ]

                st.session_state.questions = questions
                st.session_state.current_question = 0
                st.session_state.answers = []
                st.session_state.evaluations = []
                st.session_state.started = True

                st.rerun()


# -----------------------------
# INTERVIEW SCREEN
# -----------------------------
else:

    index = st.session_state.current_question
    total = len(st.session_state.questions)

    # Progress bar
    st.progress((index) / total)

    # Interview running
    if index < total:

        st.subheader(f"Question {index + 1} of {total}")

        question = st.session_state.questions[index]

        # Question card UI
        with st.container(border=True):
             st.subheader("Interview Question")
             st.write(question)

        answer = st.text_area("Your Answer", height=150, key=f"answer_{index}")

        col1, col2 = st.columns([1,1])

        with col1:
            next_btn = st.button("Next ➡️")

        with col2:
            skip_btn = st.button("Skip")

        if next_btn:

            if not answer.strip():
                st.warning("Please write an answer before continuing")

            else:

                st.session_state.answers.append(answer)

                with st.spinner("AI evaluating your answer..."):
                    result = evaluate_answer(question, answer)
                    st.session_state.evaluations.append(result)

                st.session_state.current_question += 1
                st.rerun()

        if skip_btn:
            st.session_state.answers.append("Skipped")
            st.session_state.evaluations.append("No evaluation (skipped)")
            st.session_state.current_question += 1
            st.rerun()

    # -----------------------------
    # FINAL SCREEN
    # -----------------------------
    else:

        st.success("🎉 Interview Completed!")

        st.subheader("📊 Final Report")

        with st.spinner("Generating AI report..."):
            report = generate_final_report(
                st.session_state.questions,
                st.session_state.answers,
                st.session_state.evaluations
            )

        st.markdown(
            f"""
            <div style="
                padding:20px;
                border-radius:10px;
                background-color:#e8f4ff;
                border:1px solid #b3daff;
                color:black;
            ">
            {report}
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("Restart Interview 🔁"):

            st.session_state.questions = []
            st.session_state.answers = []
            st.session_state.evaluations = []
            st.session_state.current_question = 0
            st.session_state.started = False

            st.rerun()