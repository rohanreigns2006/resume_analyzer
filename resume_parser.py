import io
import re
from pathlib import Path

from docx import Document
from pypdf import PdfReader


def extract_text_from_file(file_bytes: bytes, filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext == ".pdf":
        return _extract_from_pdf(file_bytes)
    if ext in {".docx", ".doc"}:
        return _extract_from_docx(file_bytes)
    if ext == ".txt":
        return file_bytes.decode("utf-8", errors="ignore")
    raise ValueError(f"Unsupported file type: {ext}. Use PDF, DOCX, or TXT.")


def _extract_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return "\n".join(pages).strip()


def _extract_from_docx(file_bytes: bytes) -> str:
    doc = Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs).strip()


def detect_sections(text: str) -> dict[str, str]:
    section_headers = [
        "summary", "objective", "profile", "about",
        "experience", "work experience", "employment", "professional experience",
        "education", "academic",
        "skills", "technical skills", "core competencies",
        "projects", "certifications", "achievements", "awards",
        "contact", "languages",
    ]
    lines = text.splitlines()
    sections: dict[str, list[str]] = {}
    current = "general"
    sections[current] = []

    for line in lines:
        cleaned = line.strip()
        if not cleaned:
            continue
        normalized = re.sub(r"[^a-z\s]", "", cleaned.lower()).strip()
        matched = next((h for h in section_headers if normalized == h or normalized.startswith(h)), None)
        if matched and len(cleaned) < 60:
            current = matched
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(cleaned)

    return {k: "\n".join(v) for k, v in sections.items() if v}


def word_count(text: str) -> int:
    return len(re.findall(r"\b\w+\b", text))


def has_email(text: str) -> bool:
    return bool(re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text))


def has_phone(text: str) -> bool:
    return bool(re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", text))


def has_linkedin(text: str) -> bool:
    return "linkedin.com" in text.lower()


def count_bullet_points(text: str) -> int:
    return len(re.findall(r"^[\s]*[•\-\*●▪►]\s", text, re.MULTILINE))


def count_quantified_achievements(text: str) -> int:
    patterns = [
        r"\d+%",
        r"\$[\d,]+",
        r"\d+[kKmM]\b",
        r"\b\d+\+?\s*(users|clients|customers|projects|team|employees|people)",
        r"(increased|decreased|reduced|improved|grew|saved).{0,30}\d+",
    ]
    return sum(len(re.findall(p, text, re.IGNORECASE)) for p in patterns)


def count_action_verbs(text: str) -> int:
    verbs = [
        "achieved", "built", "created", "delivered", "designed", "developed",
        "drove", "engineered", "established", "executed", "generated", "grew",
        "implemented", "improved", "increased", "launched", "led", "managed",
        "optimized", "orchestrated", "produced", "reduced", "resolved",
        "spearheaded", "streamlined", "transformed",
    ]
    lower = text.lower()
    return sum(lower.count(f" {v} ") + lower.count(f"{v} ") for v in verbs)
