import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from resume_parser import extract_text_from_file
from score import analyze_resume

load_dotenv()

AI_SYSTEM_PROMPT = """You are an expert career coach and ATS resume analyst.
Given resume text and optional job description, provide concise, actionable feedback.
Respond ONLY with valid JSON in this exact structure:
{
  "summary": "2-3 sentence overall assessment",
  "top_strengths": ["strength 1", "strength 2", "strength 3"],
  "critical_improvements": ["improvement 1", "improvement 2", "improvement 3"],
  "ats_tips": ["tip 1", "tip 2"],
  "interview_talking_points": ["point 1", "point 2"]
}
Be specific, professional, and encouraging."""


def get_ai_insights(resume_text: str, job_description: str, base_analysis: dict) -> dict | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None

    client = OpenAI(api_key=api_key)
    user_content = f"""Resume:
{resume_text[:6000]}

Job Description:
{job_description[:3000] if job_description else "Not provided"}

Current Analysis Scores:
- Overall: {base_analysis['overall_score']}/100
- Content: {base_analysis['scores']['content']}/100
- ATS: {base_analysis['scores']['ats_compatibility']}/100
- Skills found: {', '.join(base_analysis['skills']['technical'][:10])}
"""

    try:
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": AI_SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            temperature=0.4,
            max_tokens=800,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content)
    except Exception:
        return None


def analyze(file_bytes: bytes, filename: str, job_description: str = "") -> dict:
    text = extract_text_from_file(file_bytes, filename)
    if not text or len(text.strip()) < 50:
        raise ValueError("Could not extract enough text from the resume. Try a different file format.")

    analysis = analyze_resume(text, job_description)
    ai_insights = get_ai_insights(text, job_description, analysis)

    if ai_insights:
        analysis["ai_insights"] = ai_insights
        analysis["ai_enabled"] = True
    else:
        analysis["ai_enabled"] = bool(os.getenv("OPENAI_API_KEY"))

    analysis["text_preview"] = text[:500] + ("..." if len(text) > 500 else "")
    analysis["filename"] = filename
    return analysis
