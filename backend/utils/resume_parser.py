from pathlib import Path


SKILL_KEYWORDS = [
    "Python",
    "FastAPI",
    "Django",
    "React",
    "TypeScript",
    "PostgreSQL",
    "Redis",
    "Docker",
    "Kubernetes",
    "TensorFlow",
    "PyTorch",
    "Machine Learning",
    "Deep Learning",
    "LLM",
    "LangGraph",
    "SQL",
]


def extract_resume_text(path: str, content_type: str) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix in {".txt", ".md"} or content_type.startswith("text/"):
        return file_path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".docx":
        try:
            from docx import Document

            document = Document(file_path)
            return "\n".join(paragraph.text for paragraph in document.paragraphs)
        except Exception:
            return ""
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader

            reader = PdfReader(file_path)
            return "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception:
            return ""
    return ""


def structured_resume_profile(text: str) -> dict:
    lower = text.lower()
    skills = [skill for skill in SKILL_KEYWORDS if skill.lower() in lower]
    return {
        "text": text[:50000],
        "text_preview": text[:1200],
        "skills": skills,
        "status": "extracted" if text.strip() else "uploaded_no_text_extracted",
    }
