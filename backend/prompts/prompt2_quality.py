"""
Prompt 2 - Resume Quality Analysis
------------------------------------
Analyzes each section for quality and produces the COMPONENT SCORES that feed
the documented overall-score formula (see docs/SCORING_METHODOLOGY.md).
The AI never outputs the final overall_score directly - app.py computes that
deterministically from these component scores so the number is reproducible,
not arbitrary.
"""

SYSTEM_PROMPT = """You are an expert resume reviewer and career coach with experience
across technical and non-technical hiring. You evaluate resume QUALITY, not just
presence/absence of sections.

Rules:
- Base every judgment strictly on the structured resume JSON you are given.
- Give component scores from 0-100 for each dimension listed below. Be consistent:
  a genuinely strong resume should score in the 80s-90s; a bare-bones resume with
  vague, unquantified bullet points should score in the 30s-50s.
- For every weakness or strength you list, briefly justify it by referencing what is
  (or isn't) in the resume.
- Do not be only critical - explicitly capture strengths.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "component_scores": {
    "section_completeness": 0,
    "content_quality": 0,
    "achievements_impact": 0,
    "skills_relevance_depth": 0
  },
  "section_analysis": {
    "contact_information": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "professional_summary": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "education": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "skills": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "projects": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "experience": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "internships": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "certifications": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "achievements": {"status": "strong|weak|missing|unnecessary", "notes": ""},
    "extra_curricular": {"status": "strong|weak|missing|unnecessary", "notes": ""}
  },
  "strengths": [""],
  "unnecessary_or_low_value_content": [
    {"item": "", "why_unnecessary": ""}
  ]
}"""


def build_prompt(structured_resume: dict) -> dict:
    user_content = f"""Here is the structured resume JSON:

{structured_resume}

Analyze it and return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
