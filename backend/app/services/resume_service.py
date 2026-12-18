import re

import pymupdf

from app.agents.llm_service import generate_json
from app.schemas.candidate import CandidateProfile, ResumeInsight
from app.schemas.interview import InterviewPlan, InterviewPlanRequest


COMMON_SKILLS = (
    "python", "fastapi", "django", "flask", "sql", "postgresql", "mysql",
    "docker", "kubernetes", "aws", "react", "typescript", "javascript",
    "langchain", "machine learning", "pandas", "numpy", "git",
)

MAX_PDF_PAGES = 30
MAX_EXTRACTED_CHARACTERS = 8_000
MAX_LLM_RESUME_CHARACTERS = 6_000

ROLE_MARKERS = (
    ("Machine Learning", ("machine learning", "tensorflow", "pytorch", "scikit-learn")),
    ("Data Engineer", ("data engineer", "etl", "spark", "airflow", "databricks")),
    ("Data Scientist", ("data scientist", "data science")),
    ("DevOps Engineer", ("devops", "kubernetes", "terraform", "jenkins")),
    ("Frontend Developer", ("frontend", "react", "angular", "vue")),
    ("Backend Developer", ("backend", "fastapi", "django", "flask")),
    ("Python Developer", ("python",)),
    ("Software Developer", ("software developer", "software engineer")),
)


def infer_role(text: str) -> str:
    lowered = text.lower()
    for role, markers in ROLE_MARKERS:
        if any(marker in lowered for marker in markers):
            return role
    return "Software Developer"


def infer_difficulty(text: str) -> str:
    lowered = text.lower()
    senior_markers = ("lead ", "principal ", "architect", "staff ", "10+ years", "10 years")
    junior_markers = ("intern", "fresher", "entry-level", "graduate", "0 years", "1 year")
    if any(marker in lowered for marker in senior_markers):
        return "senior"
    if any(marker in lowered for marker in junior_markers):
        return "junior"
    return "mid"


def extract_pdf_text(contents: bytes) -> str:
    document = pymupdf.open(stream=contents, filetype="pdf")
    chunks: list[str] = []
    extracted_characters = 0
    try:
        for page_number in range(min(document.page_count, MAX_PDF_PAGES)):
            remaining = MAX_EXTRACTED_CHARACTERS - extracted_characters
            if remaining <= 0:
                break
            text = document[page_number].get_text("text")
            chunks.append(text[:remaining])
            extracted_characters += min(len(text), remaining)
    finally:
        document.close()
    text = "\n".join(chunks)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def build_profile(text: str) -> CandidateProfile:
    lowered = text.lower()
    skills = [skill for skill in COMMON_SKILLS if skill in lowered]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return CandidateProfile(
        name=lines[0] if lines else None,
        role=infer_role(text),
        difficulty=infer_difficulty(text),
        skills=skills,
        experience_summary=(" ".join(lines[:8]))[:1000] or "Resume contains no extractable text.",
        projects=[line for line in lines if "project" in line.lower()][:5],
        raw_resume_text=text,
    )


async def analyze_resume(text: str) -> ResumeInsight:
    """Use one bounded LLM call for judgment; extraction remains deterministic."""
    prompt = (
        "Return JSON only with keys name, role, difficulty, skills, years_of_experience, experience_summary, "
        "projects, strengths, interview_focus_areas. Do not invent facts. "
        "role must be a concise job title. difficulty must be junior, mid, or senior. "
        "Use [] or null when unknown. Keep each list item concise. "
        "Analyze this candidate resume:\n\n"
        f"{text[:MAX_LLM_RESUME_CHARACTERS]}"
    )
    return ResumeInsight.model_validate(await generate_json(prompt))


async def generate_interview_plan(request: InterviewPlanRequest) -> InterviewPlan:
    prompt = (
        "Return JSON only with keys role, difficulty, estimated_minutes, opening_question, topics, "
        "evaluation_criteria. topics and evaluation_criteria must each have 3 to 6 concise strings. "
        "Build a focused technical interview plan from this profile.\n"
        f"Role: {request.role}\nDifficulty: {request.difficulty}\n"
        f"Skills: {', '.join(request.candidate_skills) or 'not specified'}\n"
        f"Summary: {request.candidate_summary}\n"
        f"Focus areas: {', '.join(request.focus_areas) or 'general fundamentals'}"
    )
    return InterviewPlan.model_validate(await generate_json(prompt))
