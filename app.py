import os
import streamlit as st
import requests
import PyPDF2
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO


# 🔑 Paste your OpenRouter API key here
API_KEY = os.getenv("OPENROUTER_API_KEY")


API_URL = "https://openrouter.ai/api/v1/chat/completions"

st.set_page_config(page_title="Smart Interview Generator", page_icon="🎯")

st.title("🎯 Smart Interview Question Generator")
st.caption("AI-powered resume & job description aligned interview preparation tool")

# 📝 Inputs
role = st.text_input("Enter Job Role:")

difficulty = st.selectbox(
    "Select Difficulty Level",
    ["Beginner", "Intermediate", "Advanced"]
)

num_tech = st.slider("Number of Technical Questions", 3, 15, 5)
num_behav = st.slider("Number of Behavioral Questions", 2, 10, 3)

uploaded_file = st.file_uploader("Upload Resume (PDF only)", type=["pdf"])

job_description = st.text_area("Paste Job Description:")


# 📄 Extract text from uploaded PDF
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text


# 🤖 Generate Interview Questions
def generate_questions(role, difficulty, num_tech, num_behav, resume_text, job_description):
    prompt = f"""
You are a senior technical interviewer.

Job Role: {role}
Difficulty Level: {difficulty}

Candidate Resume Content:
{resume_text}

Job Description:
{job_description}

Step 1:
Identify overlapping and relevant skills between resume and job description.

Step 2:
Generate interview questions ONLY from those relevant skills.

STRICT FORMATTING RULES:

- Each question must be on a separate line.
- Each answer must be on a separate line.
- There must be one blank line between each question-answer pair.
- Do NOT combine question and answer on the same line.
- Do NOT write anything extra.

Format EXACTLY like this:

### Skill-Matched Technical Questions

Q1:
<Question text>

Answer:
<Answer text>

Q2:
<Question text>

Answer:
<Answer text>

### Skill-Matched Behavioral Questions

Q1:
<Question text>

Answer:
<Answer text>

Generate {num_tech} technical questions and {num_behav} behavioral questions.

Keep answers concise and structured.
"""

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "openai/gpt-3.5-turbo",
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    response = requests.post(API_URL, headers=headers, json=data)

    if response.status_code == 200:
        return response.json()["choices"][0]["message"]["content"]
    else:
        return f"Error: {response.json()}"


# 📄 Create downloadable PDF
def create_pdf(content):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)
    elements = []

    styles = getSampleStyleSheet()
    style = styles["Normal"]

    for line in content.split("\n"):
        elements.append(Paragraph(line, style))
        elements.append(Spacer(1, 0.2 * inch))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# ▶ Generate Button
if st.button("Generate Questions"):
    if role and uploaded_file and job_description:
        with st.spinner("Analyzing resume and generating tailored questions..."):

            resume_text = extract_text_from_pdf(uploaded_file)

            output = generate_questions(
                role,
                difficulty,
                num_tech,
                num_behav,
                resume_text,
                job_description
            )

            st.markdown(output, unsafe_allow_html=False)

            # 📥 Download as PDF
            pdf_file = create_pdf(output)

            st.download_button(
                label="📥 Download as PDF",
                data=pdf_file,
                file_name=f"{role}_interview_questions.pdf",
                mime="application/pdf"
            )

    else:
        st.warning("Please enter role, upload resume, and paste job description.")
