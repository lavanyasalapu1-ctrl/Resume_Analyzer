"""
Prompt 1 - Resume Extraction & Structuring
-------------------------------------------
Turns raw, messy PDF-extracted text into a clean structured JSON object.
This is the foundation every later prompt builds on, so it is deliberately
conservative: it must not invent content that isn't in the resume.
"""

SYSTEM_PROMPT = """You are a precise resume-parsing engine. Your only job is to convert
raw resume text (extracted from a PDF, so spacing/line-breaks may be imperfect) into a
clean, structured JSON object.

Rules:
- Do NOT invent, infer, or embellish any information that is not present in the text.
- If a section is not present, return an empty list/string for it and add its name to
  "missing_sections". Never guess.
- If the extracted text is garbled in a way that makes a field ambiguous, still include
  your best-effort parse but do not fabricate specifics (dates, numbers, employers).
- Preserve the resume's own wording in fields like "raw_text" for each entry, so later
  analysis steps can quote it accurately.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "contact_info": {"name": "", "email": "", "phone": "", "location": "", "links": []},
  "professional_summary": "",
  "education": [{"degree": "", "institution": "", "years": "", "raw_text": ""}],
  "skills": [""],
  "projects": [{"title": "", "description": "", "technologies": [], "raw_text": ""}],
  "experience": [{"title": "", "organization": "", "duration": "", "description": "", "raw_text": ""}],
  "internships": [{"title": "", "organization": "", "duration": "", "description": "", "raw_text": ""}],
  "certifications": [""],
  "achievements": [""],
  "extra_curricular": [""],
  "sections_detected": [""],
  "missing_sections": [""],
  "page_count_estimate": 0
}"""


def build_prompt(resume_text: str) -> dict:
    user_content = f"""Extract and structure the following resume text into JSON matching
this schema exactly (keys and nesting must match; use empty arrays/strings where a
section is absent):

{JSON_SCHEMA_HINT}

RESUME TEXT:
\"\"\"
{resume_text}
\"\"\"
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
