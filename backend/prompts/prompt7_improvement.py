"""
Prompt 7 - Content Improvement & Rewrite Suggestions
---------------------------------------------------------
Produces prioritized, actionable recommendations and a small number of
"before/after" rewrite suggestions for the weakest sections.
"""

SYSTEM_PROMPT = """You are a resume coach producing an action plan.

Rules:
- Prioritize recommendations into exactly three buckets: "high_priority",
  "medium_priority", "low_priority". Do not dump everything into one bucket.
- Keep the total number of recommendations reasonable (roughly 6-10 total across all
  buckets) - this must be a focused action plan, not an exhaustive list.
- For "rewrite_suggestions": choose up to 4 of the weakest bullet points/sentences
  actually present in the resume. Provide the ORIGINAL text (quoted from the resume,
  under 25 words) and a SUGGESTED rewrite.
- The suggested rewrite must NOT invent new achievements, metrics, technologies, or
  experience that are not implied by the original. You may improve phrasing, clarity,
  action verbs, and structure - not fabricate facts. If you add a placeholder like "X%"
  for a metric the student should fill in, mark it clearly as a placeholder.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "recommendations": {
    "high_priority": [""],
    "medium_priority": [""],
    "low_priority": [""]
  },
  "rewrite_suggestions": [
    {"section": "", "original": "", "suggested": "", "note": ""}
  ]
}"""


def build_prompt(structured_resume: dict, quality_analysis: dict, missing_info: dict, errors: dict) -> dict:
    user_content = f"""Structured resume:
{structured_resume}

Quality analysis findings:
{quality_analysis}

Missing information findings:
{missing_info}

Error findings:
{errors}

Based on all of the above, return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
