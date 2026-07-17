import re

TECH_SKILLS = {
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust", "ruby", "php",
    "swift", "kotlin", "scala", "r", "matlab", "sql", "html", "css", "sass", "react",
    "angular", "vue", "next.js", "node.js", "express", "django", "flask", "fastapi",
    "spring", "spring boot", ".net", "asp.net", "laravel", "rails", "graphql", "rest api",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible", "jenkins",
    "ci/cd", "git", "github", "gitlab", "linux", "bash", "powershell", "mongodb",
    "postgresql", "mysql", "redis", "elasticsearch", "kafka", "rabbitmq", "spark",
    "hadoop", "tableau", "power bi", "excel", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "keras", "nlp", "machine learning", "deep learning",
    "data analysis", "data science", "agile", "scrum", "jira", "figma", "photoshop",
    "selenium", "cypress", "jest", "pytest", "unit testing", "microservices",
    "api development", "cloud computing", "devops", "blockchain", "solidity",
    "android", "ios", "react native", "flutter", "firebase", "supabase",
}

SOFT_SKILLS = {
    "leadership", "communication", "teamwork", "problem solving", "critical thinking",
    "time management", "adaptability", "creativity", "collaboration", "negotiation",
    "presentation", "mentoring", "conflict resolution", "decision making",
    "attention to detail", "project management", "strategic planning", "analytical",
}

ACTION_VERBS = {
    "achieved", "built", "created", "delivered", "designed", "developed", "drove",
    "engineered", "established", "executed", "generated", "grew", "implemented",
    "improved", "increased", "launched", "led", "managed", "optimized", "orchestrated",
    "produced", "reduced", "resolved", "spearheaded", "streamlined", "transformed",
}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_skills(text: str) -> dict[str, list[str]]:
    normalized = _normalize(text)
    found_tech = []
    found_soft = []

    for skill in sorted(TECH_SKILLS, key=len, reverse=True):
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, normalized):
            found_tech.append(skill.title() if skill.islower() else skill)

    for skill in SOFT_SKILLS:
        if skill in normalized:
            found_soft.append(skill.title())

    return {
        "technical": sorted(set(found_tech), key=str.lower),
        "soft": sorted(set(found_soft), key=str.lower),
    }


def extract_keywords_from_job(job_description: str) -> set[str]:
    normalized = _normalize(job_description)
    keywords = set()

    for skill in TECH_SKILLS | SOFT_SKILLS:
        if re.search(r"\b" + re.escape(skill) + r"\b", normalized):
            keywords.add(skill)

    extra = re.findall(r"\b[a-z][a-z0-9+.#/-]{2,}\b", normalized)
    stop = {"the", "and", "for", "with", "you", "will", "our", "are", "have", "this", "that", "from"}
    for word in extra:
        if word not in stop and len(word) > 3:
            keywords.add(word)

    return keywords


def match_skills_to_job(resume_text: str, job_description: str) -> dict:
    resume_skills = extract_skills(resume_text)
    all_resume = {s.lower() for s in resume_skills["technical"] + resume_skills["soft"]}
    job_keywords = extract_keywords_from_job(job_description)

    matched = sorted(kw for kw in job_keywords if kw.lower() in all_resume or kw.lower() in _normalize(resume_text))
    missing = sorted(kw for kw in job_keywords if kw.lower() not in all_resume and kw.lower() not in _normalize(resume_text))

    match_pct = round((len(matched) / len(job_keywords) * 100) if job_keywords else 0)

    return {
        "matched": matched[:20],
        "missing": missing[:15],
        "match_percentage": match_pct,
        "total_job_keywords": len(job_keywords),
    }


def extract_action_verbs_used(text: str) -> list[str]:
    normalized = _normalize(text)
    return sorted(v.title() for v in ACTION_VERBS if re.search(r"\b" + re.escape(v) + r"\b", normalized))
