import re

import pymupdf

from app.schemas.candidate import CandidateProfile


COMMON_SKILLS = (
    "python", "fastapi", "django", "flask", "sql", "postgresql", "mysql",
    "docker", "kubernetes", "aws", "react", "typescript", "javascript",
    "langchain", "machine learning", "pandas", "numpy", "git",
)


def extract_pdf_text(contents: bytes) -> str:
    document = pymupdf.open(stream=contents, filetype="pdf")
    text = "\n".join(page.get_text() for page in document)
    document.close()
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def build_profile(text: str) -> CandidateProfile:
    lowered = text.lower()
    skills = [skill for skill in COMMON_SKILLS if skill in lowered]
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return CandidateProfile(
        name=lines[0] if lines else None,
        skills=skills,
        experience_summary=(" ".join(lines[:8]))[:1000] or "Resume contains no extractable text.",
        projects=[line for line in lines if "project" in line.lower()][:5],
        raw_resume_text=text,
    )
