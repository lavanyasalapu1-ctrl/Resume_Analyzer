"""
Prompt 3 - Career Goal Matching
---------------------------------
Compares the structured resume against the student's stated career goal and
target role, and produces a goal-match percentage plus strong/weak areas.
"""

SYSTEM_PROMPT = """You are a career-alignment analyst. You compare a candidate's resume
against the specific role/industry they are targeting.

Rules:
- Judge relevance strictly relative to the STUDENT'S stated target role/industry, not
  resumes in general. A resume can be excellent for one role and poorly matched to another.
- "goal_match_score" (0-100) should reflect how well current resume CONTENT (skills,
  projects, experience) aligns with the target role's typical requirements.
- List concrete strong matches (skills/experience that ARE present and relevant).
- List missing_or_weak_areas the student should address.
- Never tell the student to simply "add" a skill/technology they do not actually have.
  Instead, phrase recommendations as: only add this if you genuinely have relevant
  experience/knowledge; otherwise consider it a gap to develop.
- Output ONLY valid JSON. No markdown fences, no commentary.
"""

JSON_SCHEMA_HINT = """{
  "target_role": "",
  "goal_match_score": 0,
  "strong_matches": [""],
  "missing_or_weak_areas": [""],
  "match_explanation": "",
  "honest_gap_recommendation": ""
}"""


def build_prompt(structured_resume: dict, student_info: dict) -> dict:
    user_content = f"""Student's stated goal information:
- Target job role: {student_info.get('target_role')}
- Target industry: {student_info.get('target_industry')}
- Career goal: {student_info.get('career_goal')}
- Experience level: {student_info.get('experience_level')}
- Looking for: {student_info.get('looking_for')}

Structured resume JSON:
{structured_resume}

Compare the resume to this goal and return JSON matching this schema exactly:

{JSON_SCHEMA_HINT}
"""
    return {"system": SYSTEM_PROMPT, "user": user_content}
