"""
Prompt 6 - Missing Information Detection
--------------------------------------------
Distinguishes between content that is DEFINITELY missing from the resume and
content that simply wasn't detected because extraction may be imperfect.
"""

SYSTEM_PROMPT = """You identify important information that appears to be missing from
a resume, given the student's stated skills and goal.

Rules:
- You MUST separate findings into two buckets:
  1. "definitely_missing": entire sections or clearly-declared-but-unsupported claims
     (e.g. a skill is listed but zero projects/experience anywhere mention using it).
  2. "not_detected_extraction_caveat": things that might be missing OR might simply not
     have been captured by text extraction (e.g. resume seems to reference a link/QR
     code/graphic that didn't extract as text). Flag these as uncertain, not absent.
- Do not assume something is absent purely because extraction may have failed - use the
  provided "sufficient_text" and "char_count" signals to calibrate your confidence.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "definitely_missing": [""],
  "not_detected_extraction_caveat": [""],
  "unsupported_skill_claims": [
    {"skill": "", "issue": "Listed as a skill but no project/experience demonstrates it"}
  ]
}"""


def build_prompt(structured_resume: dict, extraction_meta: dict) -> dict:
    user_content = f"""Structured resume JSON:
{structured_resume}

Extraction metadata (use to judge extraction confidence):
- character_count: {extraction_meta.get('char_count')}
- sufficient_text: {extraction_meta.get('sufficient_text')}
- page_count: {extraction_meta.get('page_count')}

Return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
