from resume_parser import (
    count_action_verbs,
    count_bullet_points,
    count_quantified_achievements,
    detect_sections,
    has_email,
    has_linkedin,
    has_phone,
    word_count,
)
from skill_extractor import extract_skills, match_skills_to_job


def _clamp(value: float, low: float = 0, high: float = 100) -> int:
    return int(max(low, min(high, round(value))))


def _grade(score: int) -> str:
    if score >= 90:
        return "A+"
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    if score >= 50:
        return "D"
    return "F"


def score_content(text: str, sections: dict) -> tuple[int, list[str]]:
    suggestions = []
    score = 50
    words = word_count(text)

    if words >= 300:
        score += 15
    elif words >= 200:
        score += 10
    elif words < 150:
        score -= 10
        suggestions.append("Resume is too short. Aim for 300–600 words with detailed accomplishments.")

    bullets = count_bullet_points(text)
    if bullets >= 8:
        score += 10
    elif bullets >= 4:
        score += 5
    else:
        suggestions.append("Use bullet points to highlight achievements and make content scannable.")

    quantified = count_quantified_achievements(text)
    if quantified >= 5:
        score += 15
    elif quantified >= 2:
        score += 8
    else:
        suggestions.append("Add quantified results (e.g., 'Increased sales by 30%' or 'Managed team of 8').")

    verbs = count_action_verbs(text)
    if verbs >= 10:
        score += 10
    elif verbs >= 5:
        score += 5
    else:
        suggestions.append("Start bullet points with strong action verbs like 'Led', 'Developed', or 'Optimized'.")

    section_names = {s.lower() for s in sections}
    has_experience = any("experience" in s or "employment" in s for s in section_names)
    has_education = any("education" in s or "academic" in s for s in section_names)
    has_skills = any("skill" in s for s in section_names)

    if has_experience:
        score += 5
    else:
        suggestions.append("Add a clear Work Experience section with role titles and dates.")

    if has_education:
        score += 3
    if has_skills:
        score += 5
    else:
        suggestions.append("Include a dedicated Skills section listing your technical and soft skills.")

    return _clamp(score), suggestions


def score_formatting(text: str) -> tuple[int, list[str]]:
    suggestions = []
    score = 70

    if has_email(text):
        score += 8
    else:
        suggestions.append("Add a professional email address in your contact information.")

    if has_phone(text):
        score += 7
    else:
        suggestions.append("Include a phone number so recruiters can reach you easily.")

    if has_linkedin(text):
        score += 8
    else:
        suggestions.append("Add your LinkedIn profile URL to strengthen your professional presence.")

    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) > 5:
        avg_line_len = sum(len(l) for l in lines) / len(lines)
        if avg_line_len > 120:
            score -= 10
            suggestions.append("Keep lines concise. Long paragraphs are hard for ATS systems to parse.")

    if text.count("\t") > 3:
        score -= 5
        suggestions.append("Avoid tabs — use consistent spacing for better ATS compatibility.")

    return _clamp(score), suggestions


def score_ats(text: str, sections: dict) -> tuple[int, list[str]]:
    suggestions = []
    score = 60

    section_count = len([s for s in sections if s != "general"])
    if section_count >= 4:
        score += 15
    elif section_count >= 2:
        score += 8
    else:
        suggestions.append("Use standard section headers (Experience, Education, Skills) for ATS parsing.")

    skills = extract_skills(text)
    total_skills = len(skills["technical"]) + len(skills["soft"])
    if total_skills >= 8:
        score += 15
    elif total_skills >= 4:
        score += 8
    else:
        suggestions.append("Include more relevant keywords and skills that match your target role.")

    words = word_count(text)
    if 250 <= words <= 800:
        score += 10
    elif words > 1000:
        score -= 5
        suggestions.append("Resume may be too long. One page (or two for senior roles) is ideal.")

    return _clamp(score), suggestions


def generate_strengths(text: str, sections: dict, skills: dict) -> list[str]:
    strengths = []
    if count_quantified_achievements(text) >= 3:
        strengths.append("Strong use of quantified achievements that demonstrate impact.")
    if count_action_verbs(text) >= 8:
        strengths.append("Effective action-oriented language throughout the resume.")
    if len(skills["technical"]) >= 6:
        strengths.append(f"Solid technical skill set with {len(skills['technical'])} technologies listed.")
    if has_email(text) and has_phone(text):
        strengths.append("Complete contact information for recruiter outreach.")
    if any("experience" in s for s in sections):
        strengths.append("Clear work experience section with structured content.")
    if count_bullet_points(text) >= 6:
        strengths.append("Well-formatted with scannable bullet points.")
    if not strengths:
        strengths.append("Resume provides a foundation to build upon with targeted improvements.")
    return strengths[:5]


def generate_weaknesses(suggestions: list[str]) -> list[str]:
    priority = [
        s for s in suggestions
        if any(k in s.lower() for k in ("short", "quantified", "action verb", "skills", "experience"))
    ]
    return (priority or suggestions)[:5]


def compute_overall_score(content: int, formatting: int, ats: int, job_match: int | None = None) -> int:
    if job_match is not None:
        return _clamp(content * 0.35 + formatting * 0.2 + ats * 0.25 + job_match * 0.2)
    return _clamp(content * 0.4 + formatting * 0.25 + ats * 0.35)


def analyze_resume(text: str, job_description: str = "") -> dict:
    sections = detect_sections(text)
    skills = extract_skills(text)

    content_score, content_suggestions = score_content(text, sections)
    format_score, format_suggestions = score_formatting(text)
    ats_score, ats_suggestions = score_ats(text, sections)

    job_match_data = None
    job_match_score = None
    if job_description.strip():
        job_match_data = match_skills_to_job(text, job_description)
        job_match_score = job_match_data["match_percentage"]

    overall = compute_overall_score(content_score, format_score, ats_score, job_match_score)
    all_suggestions = list(dict.fromkeys(content_suggestions + format_suggestions + ats_suggestions))

    return {
        "overall_score": overall,
        "grade": _grade(overall),
        "scores": {
            "content": content_score,
            "formatting": format_score,
            "ats_compatibility": ats_score,
            "job_match": job_match_score,
        },
        "skills": skills,
        "job_match": job_match_data,
        "sections_detected": list(sections.keys()),
        "metrics": {
            "word_count": word_count(text),
            "bullet_points": count_bullet_points(text),
            "quantified_achievements": count_quantified_achievements(text),
            "action_verbs": count_action_verbs(text),
        },
        "strengths": generate_strengths(text, sections, skills),
        "weaknesses": generate_weaknesses(all_suggestions),
        "suggestions": all_suggestions[:8],
    }
