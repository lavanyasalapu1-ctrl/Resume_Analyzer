# Scoring Methodology

The project brief explicitly requires that the Overall Resume Score **not** be an
arbitrary number invented by the model. This document explains exactly how it is
calculated, so the score is reproducible and explainable.

## Why the AI doesn't just "output a score"

If we asked the AI for a single overall score directly, the same resume could get a
different number on different runs, and there would be no way to explain *why* a
resume scored 74 instead of 81. Instead:

1. Each analysis prompt outputs **component scores** for the specific dimension it is
   responsible for (never the final number).
2. `backend/scoring.py` combines those component scores with a **fixed, documented
   weight formula** to compute the one Overall Resume Score shown to the student.

This means the same structured inputs always produce the same overall score, and every
point of the score can be traced back to a specific, explained component.

## The formula

```
Overall Score =
      0.20 × Section Completeness
    + 0.20 × Content Quality
    + 0.15 × Achievements & Impact
    + 0.15 × Skills Relevance & Depth
    + 0.15 × ATS Readiness
    + 0.15 × Consistency (grammar / formatting / errors)
```

All six inputs are 0-100 scores. The weighted sum is rounded to the nearest whole
number and clamped to the 0-100 range (see `compute_overall_score()` in
`backend/scoring.py`).

## Where each component comes from

| Component | Produced by | What it measures |
|---|---|---|
| Section Completeness | Prompt 2 (Quality Analysis) | Are the sections a resume needs present, and are they populated with real content (not placeholders)? |
| Content Quality | Prompt 2 (Quality Analysis) | Clarity, specificity, and professionalism of the writing in each section. |
| Achievements & Impact | Prompt 2 (Quality Analysis) | Whether experience/projects describe measurable outcomes rather than just duties. |
| Skills Relevance & Depth | Prompt 2 (Quality Analysis) | Whether listed skills are backed by evidence (projects/experience) and relevant to the resume as a whole. |
| ATS Readiness | Prompt 4 (ATS Analysis) | Structural parseability: headings, formatting, keyword presence. |
| Consistency | Prompt 5 (Error Detection) | Inverse of the number/severity of grammar, formatting, and consistency issues found. |

## Why these weights

- **Section Completeness + Content Quality (40% combined)** are weighted highest
  because a resume's core job — clearly communicating who the candidate is and what
  they've done — depends most on these.
- **Achievements & Impact + Skills Relevance (30% combined)** matter for how
  convincing the resume is to a human reviewer.
- **ATS Readiness + Consistency (30% combined)** matter for whether the resume even
  gets seen and doesn't undermine an otherwise strong candidate with avoidable errors.

## Goal Match Score is separate

The **Goal Match Score** (shown alongside the Overall Score) is intentionally *not*
part of the Overall Score formula. A resume can be well-written and internally
consistent (high Overall Score) while still being a poor fit for a specific target
role (lower Goal Match Score) — these are different questions, and conflating them
would hide useful signal from the student.

## Limitations

- Component scores are still produced by an LLM judgment call, not a purely
  mechanical rule. The methodology's contribution is making the *combination*
  deterministic and transparent, not eliminating AI judgment from the underlying
  assessments.
- Scores should be read as directional feedback, not an exact, universally-agreed
  measure of resume quality — no such universal measure exists.
