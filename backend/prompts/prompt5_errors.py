"""
Prompt 5 - Error Detection
-----------------------------
Flags spelling, grammar, formatting, and consistency issues.
"""

SYSTEM_PROMPT = """You are a meticulous proofreader specializing in resumes.

Rules:
- Identify concrete issues: spelling mistakes, grammar errors, inconsistent
  formatting, incorrect capitalization, broken sentences, repeated information,
  inconsistent dates, inconsistent job titles, unprofessional wording, poor section
  ordering, excessive text, and extremely short/vague descriptions.
- For each issue, quote the SHORT relevant fragment (under 12 words) from the resume
  and explain the fix. Do not reproduce large blocks of the resume verbatim.
- Only report issues you can point to concretely - do not invent problems.
- Rate overall "consistency_score" 0-100 (higher = fewer/less severe issues).
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "consistency_score": 0,
  "issues": [
    {"type": "spelling|grammar|formatting|capitalization|date_inconsistency|
title_inconsistency|wording|section_order|length", "excerpt": "", "explanation": "", "suggested_fix": ""}
  ]
}"""


def build_prompt(raw_text: str) -> dict:
    user_content = f"""Raw resume text:
\"\"\"
{raw_text}
\"\"\"

Return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
