from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session,
    send_file
)

from flask_session import Session

import os
import re
import io

import PyPDF2

from dotenv import load_dotenv

import google.generativeai as genai

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.styles import getSampleStyleSheet


# ==================================================
# Flask Setup
# ==================================================

app = Flask(__name__)

app.config["SECRET_KEY"] = "resume_simulator_secret"

app.config["SESSION_TYPE"] = "filesystem"

Session(app)


# ==================================================
# Gemini Setup
# ==================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)

try:
    model = genai.GenerativeModel(
        "gemini-2.5-flash"
    )
except:
    model = None


# ==================================================
# Upload Folder
# ==================================================

UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


# ==================================================
# Demo Login
# ==================================================

USERNAME = "admin"
PASSWORD = "admin123"


# ==================================================
# Skills Master List
# ==================================================

skills_master = [
    "Python",
    "Java",
    "C",
    "C++",
    "SQL",
    "MySQL",
    "Flask",
    "HTML",
    "CSS",
    "JavaScript",
    "Machine Learning",
    "Deep Learning",
    "Tableau",
    "Excel",
    "Pandas",
    "NumPy",
    "DBMS",
    "Data Structures",
    "Power BI",
    "AWS",
    "Docker",
    "Git",
    "GitHub",
    "TensorFlow",
    "Keras",
    "Scikit Learn",
    "Linux"
]


# ==================================================
# Resume Text Extraction
# ==================================================

def extract_text(pdf_path):

    text = ""

    try:

        with open(pdf_path, "rb") as file:

            reader = PyPDF2.PdfReader(file)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

    except Exception as e:

        print("PDF Error:", e)

    return text


# ==================================================
# Skill Extraction
# ==================================================

def extract_skills(text):

    found = []

    lower_text = text.lower()

    for skill in skills_master:

        if skill.lower() in lower_text:
            found.append(skill)

    return found


# ==================================================
# Project Extraction
# ==================================================

def extract_projects(text):

    projects = []

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if "project" in line.lower():

            projects.append(line)

    return projects[:10]


# ==================================================
# Education Extraction
# ==================================================

def extract_education(text):

    keywords = [
        "b.tech",
        "btech",
        "bca",
        "mca",
        "degree",
        "computer science",
        "b.sc",
        "bsc",
        "master",
        "engineering"
    ]

    education = []

    lines = text.split("\n")

    for line in lines:

        for keyword in keywords:

            if keyword in line.lower():

                education.append(line.strip())
                break

    return education[:10]


# ==================================================
# ATS Score
# ==================================================

def calculate_ats(text):

    score = 30

    lower = text.lower()

    if "project" in lower:
        score += 15

    if "skill" in lower:
        score += 10

    if "education" in lower:
        score += 10

    if "experience" in lower:
        score += 15

    if "internship" in lower:
        score += 10

    if len(text) > 1000:
        score += 5

    if len(text) > 2000:
        score += 5

    return min(score, 100)


# ==================================================
# Resume Summary
# ==================================================

def create_resume_summary(
    skills,
    projects,
    education
):

    return {
        "skills_count": len(skills),
        "projects_count": len(projects),
        "education_count": len(education)
    }


# ==================================================
# AI Resume Suggestions
# ==================================================

def get_resume_suggestions(resume_text):

    prompt = f"""
You are an ATS expert.

Analyze the resume and return:

STRENGTHS:
(3 points)

WEAKNESSES:
(3 points)

MISSING SKILLS:
(important missing skills)

ATS IMPROVEMENTS:
(ATS optimization suggestions)

CAREER SUGGESTIONS:
(career guidance)

Resume:

{resume_text}
"""

    try:

        if model:

            response = model.generate_content(
                prompt
            )

            return response.text

    except Exception as e:

        print("Suggestion Error:", e)

    return """
STRENGTHS:
• Good educational background
• Technical profile detected
• Resume contains useful information

WEAKNESSES:
• Limited project explanation
• Missing measurable achievements
• Missing advanced keywords

MISSING SKILLS:
• AWS
• Docker
• GitHub

ATS IMPROVEMENTS:
• Add quantified achievements
• Improve project descriptions
• Add industry keywords

CAREER SUGGESTIONS:
• Build portfolio projects
• Contribute to GitHub
• Prepare for technical interviews
"""


# ==================================================
# Question Generator
# ==================================================

def generate_questions(resume_text):

    prompt = f"""
Based on this resume generate
10 interview questions.

Mix:

- Python
- DBMS
- Projects
- HR
- Technical

Questions only.

Resume:

{resume_text}
"""

    try:

        if model:

            response = model.generate_content(
                prompt
            )

            questions = []

            for line in response.text.split("\n"):

                line = line.strip()

                if len(line) > 5:
                    questions.append(line)

            if questions:
                return questions

    except Exception as e:

        print("Question Error:", e)

    return [
        "Tell me about yourself.",
        "Explain Python decorators.",
        "What is Flask?",
        "What is SQL JOIN?",
        "Explain your final year project.",
        "What is Machine Learning?",
        "Difference between list and tuple?",
        "Explain DBMS normalization.",
        "Why should we hire you?",
        "What are your strengths?"
    ]
# ==================================================
# Smart Score Extraction
# ==================================================

def extract_score(feedback):

    try:

        match = re.search(
            r'(\d+)\s*/\s*10',
            feedback
        )

        if match:

            score = int(match.group(1))

            return min(score, 10)

    except:
        pass

    return 5


# ==================================================
# AI Answer Evaluation
# ==================================================

def evaluate_answer(question, answer):

    answer = answer.strip()

    if len(answer) < 10:

        return """
Score: 1/10

Feedback:
Your answer is extremely short and does not explain the concept.

Improvement Tips:
• Explain the concept clearly.
• Use technical terminology.
• Provide an example.
• Write complete sentences.
"""

    if len(answer) < 25:

        return """
Score: 3/10

Feedback:
Your answer contains only a few words and lacks explanation.

Improvement Tips:
• Define the concept.
• Explain how it works.
• Add an example.
• Include practical usage.
"""

    prompt = f"""
You are a professional interview evaluator.

Question:
{question}

Candidate Answer:
{answer}

Evaluate strictly.

Return ONLY:

Score: X/10

Feedback:
2-4 lines

Improvement Tips:
3 bullet points
"""

    try:

        if model:

            response = model.generate_content(
                prompt
            )

            return response.text

    except Exception as e:

        print("Evaluation Error:", e)

    # Fallback evaluation when quota ends

    word_count = len(answer.split())

    if word_count < 15:

        score = 4

    elif word_count < 40:

        score = 6

    else:

        score = 8

    return f"""
Score: {score}/10

Feedback:
Gemini quota limit reached.

Basic evaluation used.

Your answer contains approximately {word_count} words.

Improvement Tips:
• Add technical depth.
• Include examples.
• Explain concepts step-by-step.
"""


# ==================================================
# Interview Statistics
# ==================================================

def update_interview_stats(score):

    total_score = session.get(
        "total_score",
        0
    )

    total_questions = session.get(
        "total_questions",
        0
    )

    session["total_score"] = (
        total_score + score
    )

    session["total_questions"] = (
        total_questions + 1
    )


# ==================================================
# Overall Performance
# ==================================================

def get_overall_performance():

    total_score = session.get(
        "total_score",
        0
    )

    total_questions = session.get(
        "total_questions",
        0
    )

    if total_questions == 0:

        return {
            "average": 0,
            "grade": "N/A"
        }

    average = round(
        total_score / total_questions,
        2
    )

    if average >= 8:
        grade = "Excellent"

    elif average >= 6:
        grade = "Good"

    elif average >= 4:
        grade = "Average"

    else:
        grade = "Needs Improvement"

    return {
        "average": average,
        "grade": grade
    }


# ==================================================
# PDF Report Generator
# ==================================================

def create_pdf_report():

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    story = []

    performance = get_overall_performance()

    story.append(
        Paragraph(
            "AI Interview Report",
            styles["Title"]
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"Questions Answered: "
            f"{session.get('total_questions',0)}",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"Average Score: "
            f"{performance['average']}/10",
            styles["BodyText"]
        )
    )

    story.append(
        Paragraph(
            f"Grade: "
            f"{performance['grade']}",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 20))

    doc.build(story)

    buffer.seek(0)

    return buffer
# ==================================================
# Routes
# ==================================================

@app.route("/")
def login():

    return render_template(
        "login.html"
    )


@app.route("/login", methods=["POST"])
def do_login():

    username = request.form["username"]

    password = request.form["password"]

    if (
        username == USERNAME
        and
        password == PASSWORD
    ):

        session["user"] = username

        session["total_score"] = 0
        session["total_questions"] = 0

        return redirect("/home")

    return render_template(
        "login.html",
        error="Invalid Credentials"
    )


@app.route("/home")
def home():

    if "user" not in session:

        return redirect("/")

    return render_template(
        "index.html"
    )


# ==================================================
# Resume Analysis
# ==================================================

@app.route("/analyze", methods=["POST"])
def analyze():

    if "user" not in session:

        return redirect("/")

    file = request.files["resume"]

    filepath = os.path.join(
        UPLOAD_FOLDER,
        file.filename
    )

    file.save(filepath)

    resume_text = extract_text(
        filepath
    )

    session["resume_text"] = resume_text

    ats = calculate_ats(
        resume_text
    )

    skills = extract_skills(
        resume_text
    )

    projects = extract_projects(
        resume_text
    )

    education = extract_education(
        resume_text
    )

    suggestions = get_resume_suggestions(
        resume_text
    )

    summary = create_resume_summary(
        skills,
        projects,
        education
    )

    return render_template(
        "result.html",
        ats=ats,
        skills=skills,
        projects=projects,
        education=education,
        suggestions=suggestions,
        summary=summary
    )


# ==================================================
# Start Interview
# ==================================================

@app.route("/start_interview")
def start_interview():

    if "user" not in session:

        return redirect("/")

    resume_text = session.get(
        "resume_text",
        ""
    )

    mode = request.args.get(
        "mode",
        "text"
    )

    questions = generate_questions(
        resume_text
    )

    session["questions"] = questions

    return render_template(
        "interview.html",
        questions=questions,
        mode=mode
    )


# ==================================================
# Submit Answer
# ==================================================

@app.route(
    "/submit_answer",
    methods=["POST"]
)
def submit_answer():

    question = request.form["question"]

    answer = request.form["answer"]

    feedback = evaluate_answer(
        question,
        answer
    )

    score = extract_score(
        feedback
    )

    update_interview_stats(
        score
    )

    performance = (
        get_overall_performance()
    )

    return render_template(
        "report.html",
        question=question,
        answer=answer,
        feedback=feedback,
        score=score,
        performance=performance
    )


# ==================================================
# Final Report Page
# ==================================================

@app.route("/final_report")
def final_report():

    performance = (
        get_overall_performance()
    )

    return render_template(
        "final_report.html",
        average=performance["average"],
        grade=performance["grade"],
        total_questions=session.get(
            "total_questions",
            0
        )
    )


# ==================================================
# Download PDF Report
# ==================================================

@app.route("/download_report")
def download_report():

    pdf = create_pdf_report()

    return send_file(
        pdf,
        as_attachment=True,
        download_name="Interview_Report.pdf",
        mimetype="application/pdf"
    )


# ==================================================
# Logout
# ==================================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ==================================================
# Run App
# ==================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )