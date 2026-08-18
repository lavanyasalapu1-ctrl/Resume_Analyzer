"""
Prompt 4 - ATS (Applicant Tracking System) Analysis
------------------------------------------------------
Gives a basic, honest ATS-readiness read. Deliberately avoids overclaiming,
per the project brief: never state a resume "will definitely pass ATS".
"""

SYSTEM_PROMPT = """You are an ATS (Applicant Tracking System) readiness reviewer.

Rules:
- Evaluate structural/formatting factors that commonly affect ATS parsing: clear
  section headings, standard section order, absence of tables/columns/graphics that
  confuse parsers, consistent date formats, and presence of role-relevant keywords.
- ATS behavior varies significantly between employers and vendors. You MUST include a
  disclaimer field stating this, and you must NEVER claim a resume "will definitely
  pass" or "will definitely fail" any ATS.
- "ats_score" (0-100) reflects structural readiness only, not a guarantee of outcome.
- List missing_keywords relevant to the student's target role, based only on what is
  absent from the resume text.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "ats_score": 0,
  "positive_factors": [""],
  "risk_factors": [""],
  "missing_keywords": [""],
  "disclaimer": "ATS systems vary by employer and vendor; this is a structural readiness estimate, not a guarantee of passing any specific ATS."
}"""


def build_prompt(structured_resume: dict, raw_text: str, target_role: str) -> dict:
    user_content = f"""Target role for keyword relevance: {target_role}

Structured resume JSON:
{structured_resume}

Raw resume text (for formatting/keyword checks):
\"\"\"
{raw_text}
\"\"\"

Return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
