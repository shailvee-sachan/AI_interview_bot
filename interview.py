from google import genai
from dotenv import load_dotenv
import os

# -----------------------------
# Load API Key
# -----------------------------
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Create Gemini client
client = genai.Client(api_key=api_key)

# Gemini model
MODEL = "gemini-2.5-flash"


# -----------------------------
# 1. Generate Questions
# -----------------------------
def generate_questions(role, resume_text=""):
    prompt = f"""
You are an expert technical interviewer.

Candidate Role:
{role}

Candidate Resume:
{resume_text}

Generate EXACTLY 5 interview questions.

Rules:
- If a resume is provided, ask questions based on the candidate's skills, projects, and experience.
- If no resume is provided, ask normal interview questions for the role.
- Start with basic questions and gradually increase the difficulty.
- One question per line.
- No numbering.
- No bullet points.
- Output only the questions.
"""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text

    except Exception:
        return "ERROR: Unable to generate interview questions. Gemini API quota exceeded or service unavailable."


# -----------------------------
# 2. Evaluate Answer
# -----------------------------
def evaluate_answer(question, answer):
    prompt = f"""
You are an expert interviewer.

Evaluate the following answer.

Question:
{question}

Answer:
{answer}

Provide:

Score: X/10

Feedback:
...

Improvements:
...
"""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text

    except Exception:
        return "ERROR: Unable to evaluate the answer. Gemini API quota exceeded or service unavailable."


# -----------------------------
# 3. Final Interview Report
# -----------------------------
def generate_final_report(questions, answers, evaluations):
    prompt = f"""
You are an expert technical interviewer.

Based on the full interview, generate a final report.

QUESTIONS:
{questions}

ANSWERS:
{answers}

EVALUATIONS:
{evaluations}

Provide:

1. Overall Score (0–10)
2. Strengths
3. Weaknesses
4. Final Verdict (Hire / No Hire / Maybe)
5. Summary

Keep it structured and professional.
"""

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=prompt
        )
        return response.text

    except Exception:
        return "ERROR: Unable to generate the final report. Gemini API quota exceeded or service unavailable."