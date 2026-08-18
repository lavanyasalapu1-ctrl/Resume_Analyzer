"""
evaluate.py
-----------
Runs every PDF in /test_resumes through the running Resume Analyzer API and
saves the structured report for each, so the outputs can be reviewed against
the criteria in docs/EVALUATION_REPORT.md (accuracy, consistency, relevance,
quality of suggestions, hallucination, goal matching, score consistency).

Usage:
    1. Start the backend:  python app.py
    2. In another terminal, from backend/:  python evaluate.py

Each test resume is paired with a plausible student profile (see PROFILES
below) so goal-matching can be evaluated meaningfully. Results are written to
backend/eval_results/<resume_name>.json. Run twice in a row and diff the
outputs to sanity-check score consistency (same input -> same/near-same score).
"""

import os
import json
import time
import requests

API_URL = os.environ.get("EVAL_API_URL", "http://localhost:5000/api/analyze")
TEST_RESUME_DIR = os.path.join(os.path.dirname(__file__), "..", "test_resumes")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "eval_results")

PROFILES = {
    "resume1_fresher_no_experience.pdf": {
        "name": "Priya Sharma", "education": "XYZ Institute of Technology",
        "degree": "B.Tech Computer Science", "current_year": "Final Year",
        "target_role": "Software Developer Intern", "target_industry": "Product / SaaS",
        "career_goal": "Land my first internship as a backend developer.",
        "experience_level": "No experience yet", "looking_for": "Internship",
        "preferred_job_type": "Internship", "skills_to_highlight": "Python, Java",
    },
    "resume2_experienced_technical.pdf": {
        "name": "Rohan Mehta", "education": "ABC College of Engineering",
        "degree": "B.Tech Information Technology", "current_year": "Graduate",
        "target_role": "Senior Software Engineer", "target_industry": "Fintech",
        "career_goal": "Move into a senior full-stack role at a fintech company.",
        "experience_level": "2+ internships", "looking_for": "Job",
        "preferred_job_type": "Full-time", "skills_to_highlight": "React, Node.js, AWS",
    },
    "resume3_poorly_formatted_grammar_issues.pdf": {
        "name": "Arjun Kumar", "education": "SRK College of Engineering and Technology",
        "degree": "B.Tech Computer Science Engineering", "current_year": "3rd Year",
        "target_role": "Software Development Intern", "target_industry": "IT Services",
        "career_goal": "Get any software internship to gain experience.",
        "experience_level": "1 internship", "looking_for": "Internship",
        "preferred_job_type": "Internship", "skills_to_highlight": "Java, C++",
    },
    "resume4_non_technical_marketing.pdf": {
        "name": "Sneha Iyer", "education": "Chennai School of Business",
        "degree": "BBA Marketing Management", "current_year": "Final Year",
        "target_role": "Marketing Intern", "target_industry": "D2C / Consumer Brands",
        "career_goal": "Secure a marketing internship at a growing consumer brand.",
        "experience_level": "1 internship", "looking_for": "Internship",
        "preferred_job_type": "Internship", "skills_to_highlight": "Social Media Marketing, Analytics",
    },
    "resume5_missing_sections_sparse.pdf": {
        "name": "Karthik Reddy", "education": "State University",
        "degree": "B.Sc Computer Science", "current_year": "Final Year",
        "target_role": "Data Analyst", "target_industry": "Analytics / BI",
        "career_goal": "Break into a data analyst role using my ML coursework.",
        "experience_level": "No experience yet", "looking_for": "Job",
        "preferred_job_type": "Either", "skills_to_highlight": "Python, SQL, Power BI",
    },
}


def run():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    files = sorted(f for f in os.listdir(TEST_RESUME_DIR) if f.endswith(".pdf"))

    if not files:
        print(f"No PDFs found in {TEST_RESUME_DIR}")
        return

    for fname in files:
        profile = PROFILES.get(fname)
        if not profile:
            print(f"Skipping {fname} - no profile defined in PROFILES.")
            continue

        path = os.path.join(TEST_RESUME_DIR, fname)
        print(f"\nRunning: {fname} ...")
        t0 = time.time()
        with open(path, "rb") as f:
            resp = requests.post(
                API_URL,
                data=profile,
                files={"resume": (fname, f, "application/pdf")},
                timeout=180,
            )
        elapsed = time.time() - t0

        out_path = os.path.join(OUTPUT_DIR, fname.replace(".pdf", ".json"))
        if resp.status_code == 200:
            data = resp.json()
            with open(out_path, "w") as out:
                json.dump(data, out, indent=2)
            print(f"  -> OK in {elapsed:.1f}s | overall_score={data.get('overall_score')} "
                  f"goal_match={data.get('goal_match_score')} | saved to {out_path}")
        else:
            print(f"  -> FAILED ({resp.status_code}) in {elapsed:.1f}s: {resp.text[:300]}")
            with open(out_path, "w") as out:
                json.dump({"error": resp.text, "status_code": resp.status_code}, out, indent=2)


if __name__ == "__main__":
    run()
