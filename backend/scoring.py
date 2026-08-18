"""
scoring.py
----------
Computes the final Overall Resume Score deterministically from AI-produced
component scores, so the number is reproducible and documented rather than
an arbitrary single value the model invents on the spot.

See docs/SCORING_METHODOLOGY.md for the full write-up of this formula.

Weights:
  Section Completeness   20%
  Content Quality        20%
  Achievements & Impact  15%
  Skills Relevance/Depth 15%
  ATS Readiness          15%
  Consistency (errors)   15%
"""

WEIGHTS = {
    "section_completeness": 0.20,
    "content_quality": 0.20,
    "achievements_impact": 0.15,
    "skills_relevance_depth": 0.15,
    "ats_score": 0.15,
    "consistency_score": 0.15,
}


def compute_overall_score(component_scores: dict, ats_score: int, consistency_score: int) -> int:
    values = {
        "section_completeness": component_scores.get("section_completeness", 0),
        "content_quality": component_scores.get("content_quality", 0),
        "achievements_impact": component_scores.get("achievements_impact", 0),
        "skills_relevance_depth": component_scores.get("skills_relevance_depth", 0),
        "ats_score": ats_score or 0,
        "consistency_score": consistency_score or 0,
    }

    total = sum(values[k] * WEIGHTS[k] for k in WEIGHTS)
    return round(max(0, min(100, total)))
