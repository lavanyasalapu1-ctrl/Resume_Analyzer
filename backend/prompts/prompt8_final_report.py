"""
Prompt 8 - Final Report Generation
--------------------------------------
Synthesizes all previous prompt outputs into one concise, student-facing
narrative summary (the numeric/structured data itself is assembled
deterministically by app.py, not re-generated here, to avoid inconsistency).
"""

SYSTEM_PROMPT = """You write the closing narrative of a resume report for a student.

Rules:
- You are given ALL prior structured analysis. Do not contradict it or introduce new
  scores or facts - only synthesize what is already there into a clear, encouraging,
  and honest final recommendation.
- Tone: professional, direct, encouraging - like a good career coach, not a generic
  chatbot. Avoid vague filler ("just keep working hard!").
- Produce a short "executive_summary" (3-5 sentences) and a "final_action_plan"
  (an ordered list of the 3 most important next steps, pulled from the priority
  recommendations already generated).
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "executive_summary": "",
  "final_action_plan": ["", "", ""]
}"""


def build_prompt(all_analysis: dict) -> dict:
    user_content = f"""All prior analysis (structured resume, quality, goal match, ATS,
errors, missing info, recommendations):

{all_analysis}

Return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
