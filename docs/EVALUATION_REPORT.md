# Testing & Evaluation Report

This document covers the test set used for this project and the evaluation protocol.
Because scoring depends on live calls to the Anthropic API, this report is a
**methodology + how-to-run** document with a results template — run
`backend/evaluate.py` with your own API key to populate real numbers, then fill in
the tables below.

## 1. Test resume set

Five PDFs in `/test_resumes` were built to deliberately stress-test different
situations described in the project brief:

| File | Profile | Designed to test |
|---|---|---|
| `resume1_fresher_no_experience.pdf` | Final-year CS student, no internships, generic objective, thin projects | Fresher/no-experience handling, weak-summary detection, vague project descriptions |
| `resume2_experienced_technical.pdf` | 2 years experience, strong metrics, certifications, clean formatting | "Strong resume" baseline — should score high, few errors, good goal match for a senior SWE role |
| `resume3_poorly_formatted_grammar_issues.pdf` | Lowercase headings, spelling/grammar errors, duplicate skills, excessive personal details (religion, blood group, etc.) | Grammar/error detection, over-sharing detection, inconsistent formatting |
| `resume4_non_technical_marketing.pdf` | Marketing student, internship with real metrics, relevant certifications | Non-technical resume handling, goal matching outside of software roles |
| `resume5_missing_sections_sparse.pdf` | Only name, email, education, and a skills list — no projects/experience/summary | Missing-section detection, "definitely missing" vs low-confidence extraction, unsupported skill claims (e.g. "Deep Learning" listed with zero supporting projects) |

This set intentionally covers: freshers, experienced candidates, technical and
non-technical resumes, a strong resume, a poorly formatted resume with grammar
mistakes, and a resume with missing sections and unsupported skill claims — matching
the coverage list in the project brief.

## 2. How to run the evaluation

```bash
cd backend
# Terminal 1
python app.py

# Terminal 2
python evaluate.py
```

`evaluate.py` posts each PDF (paired with a realistic student profile hard-coded in
the script) to `/api/analyze` and saves the full structured report to
`backend/eval_results/<name>.json`. Run it twice back-to-back to check score
consistency (see criterion 7 below).

## 3. Evaluation criteria and how each is assessed

| Criterion | How it's evaluated |
|---|---|
| **Accuracy** | Manually compare `section_analysis`, `grammar_issues`, and `missing_information` against the actual resume content. Every flagged issue should point to something genuinely present (or absent) in the source PDF. |
| **Consistency** | Do section statuses agree with each other? E.g. a section marked `"missing"` in `section_analysis` should also appear in `missing_sections`, not contradict `strengths`. |
| **Relevance** | For resume4 (marketing) and resume5 (data-leaning skills), confirm `goal_match` and `skill_gaps` reference role-appropriate criteria rather than generic software-engineering language. |
| **Quality of suggestions** | Review `rewrite_suggestions` and `improvements` — are they specific and actionable, or generic filler like "add more skills"? |
| **Hallucination** | For every `rewrite_suggestions[].suggested` entry, confirm no new employer, metric, or technology was invented that isn't implied by `original`. This is the single most important check per the project brief ("must not invent achievements"). |
| **Goal matching** | For resume1 vs. a Software Developer Intern goal, and resume5 vs. a Data Analyst goal, confirm `strong_matches` / `missing_or_weak_areas` are role-specific, not copy-pasted between runs. |
| **Score consistency** | Run the same resume twice; `overall_score` should be identical or within a few points (the underlying LLM component scores have some natural variance, but the deterministic weighting formula in `scoring.py` should keep the final number stable — see `docs/SCORING_METHODOLOGY.md`). |

## 4. Results template

Fill this in after running `evaluate.py` with a live API key.

| Resume | Overall Score (run 1) | Overall Score (run 2) | Goal Match % | Hallucination found? (Y/N) | Notes |
|---|---|---|---|---|---|
| resume1_fresher_no_experience | | | | | |
| resume2_experienced_technical | | | | | |
| resume3_poorly_formatted_grammar_issues | | | | | |
| resume4_non_technical_marketing | | | | | |
| resume5_missing_sections_sparse | | | | | |

## 5. Expected qualitative outcomes (used as a sanity check)

- `resume2_experienced_technical` should score noticeably higher overall than
  `resume3_poorly_formatted_grammar_issues` and `resume5_missing_sections_sparse`.
- `resume3` should produce the most `grammar_issues` entries of the set, and its
  `unnecessary_content` list should flag the personal-details block (father's name,
  religion, blood group, etc.) as over-sharing.
- `resume5` should have `missing_sections` include at minimum "professional_summary",
  "projects", and "experience", and should list "Deep Learning" / "Computer Vision"
  under `unsupported_skill_claims` since no project or experience entry demonstrates
  them.
- `resume1`'s rewrite suggestions for "Made a website using React"-style bullets
  should improve phrasing/specificity without inventing new metrics that weren't
  implied by the original line.
- No report, for any resume, should ever claim a resume "will definitely pass ATS" —
  `ats_analysis.disclaimer` should always be present and hedge appropriately.

## 6. Known limitations of this evaluation

- Automated scoring of "hallucination" and "quality of suggestions" still requires a
  human reviewer reading the JSON output side-by-side with the source PDF; this
  report does not include a fully automated hallucination-detection step.
- LLM outputs can vary run-to-run even at low temperature; the results template
  above is designed to make that variance visible (two runs per resume) rather than
  to hide it.
