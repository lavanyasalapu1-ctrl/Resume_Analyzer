"""
app.py
------
AI-Powered Resume Analyzer & Career Resume Coach - Backend

Flow:
  1. Receive student info + PDF upload
  2. Validate & extract text from the PDF (pdf_utils.py)
  3. Run the 8-prompt analysis pipeline against the Anthropic API
  4. Deterministically compute the overall score (scoring.py)
  5. Assemble and return one structured JSON report to the frontend

No resume file or extracted text is written to disk or a database - see
docs/PRIVACY_SECURITY.md for the full data-handling policy.
"""

import os
import traceback
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from pdf_utils import validate_pdf_bytes, extract_text_from_pdf, PDFValidationError
from ai_client import call_structured
from scoring import compute_overall_score

from prompts import prompt1_extraction
from prompts import prompt2_quality
from prompts import prompt3_goal_match
from prompts import prompt4_ats
from prompts import prompt5_errors
from prompts import prompt6_missing
from prompts import prompt7_improvement
from prompts import prompt8_final_report

load_dotenv()

app = Flask(__name__)
CORS(app)

MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", 8))
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/api/analyze", methods=["POST"])
def analyze():
    # ---- 1. Collect student info -------------------------------------------------
    student_info = {
        "name": request.form.get("name", "").strip(),
        "education": request.form.get("education", "").strip(),
        "degree": request.form.get("degree", "").strip(),
        "current_year": request.form.get("current_year", "").strip(),
        "target_role": request.form.get("target_role", "").strip(),
        "target_industry": request.form.get("target_industry", "").strip(),
        "career_goal": request.form.get("career_goal", "").strip(),
        "experience_level": request.form.get("experience_level", "").strip(),
        "looking_for": request.form.get("looking_for", "").strip(),
        "preferred_job_type": request.form.get("preferred_job_type", "").strip(),
        "skills_to_highlight": request.form.get("skills_to_highlight", "").strip(),
    }

    if not student_info["target_role"]:
        return jsonify({"error": "Target job role is required."}), 400

    if "resume" not in request.files:
        return jsonify({"error": "No resume file uploaded."}), 400

    file = request.files["resume"]
    if file.filename == "":
        return jsonify({"error": "No resume file selected."}), 400
    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are accepted."}), 400

    file_bytes = file.read()

    # ---- 2. Validate & extract ------------------------------------------------
    try:
        validate_pdf_bytes(file_bytes, max_size_mb=MAX_UPLOAD_MB)
        extraction = extract_text_from_pdf(file_bytes)
    except PDFValidationError as e:
        return jsonify({"error": str(e)}), 400
    except Exception:
        traceback.print_exc()
        return jsonify({"error": "Could not process this PDF. Please try a different file."}), 400

    # Explicitly discard the raw file bytes now that text has been extracted.
    del file_bytes

    if not extraction["sufficient_text"]:
        return jsonify({
            "error": (
                "We couldn't extract enough readable text from this PDF "
                f"(only {extraction['char_count']} characters found). This usually means "
                "the resume is a scanned image rather than real text. Please upload a "
                "text-based PDF (exported directly from Word/Google Docs/Canva, not a scan)."
            )
        }), 422

    raw_text = extraction["text"]

    try:
        # ---- 3. Prompt pipeline ------------------------------------------------
        p1 = prompt1_extraction.build_prompt(raw_text)
        structured_resume = call_structured(p1["system"], p1["user"], max_tokens=4000)

        p2 = prompt2_quality.build_prompt(structured_resume)
        quality = call_structured(p2["system"], p2["user"], max_tokens=3500)

        p3 = prompt3_goal_match.build_prompt(structured_resume, student_info)
        goal_match = call_structured(p3["system"], p3["user"], max_tokens=3000)

        p4 = prompt4_ats.build_prompt(structured_resume, raw_text, student_info["target_role"])
        ats = call_structured(p4["system"], p4["user"], max_tokens=2500)

        p5 = prompt5_errors.build_prompt(raw_text)
        errors = call_structured(p5["system"], p5["user"], max_tokens=3000)

        p6 = prompt6_missing.build_prompt(structured_resume, extraction)
        missing_info = call_structured(p6["system"], p6["user"], max_tokens=2500)

        p7 = prompt7_improvement.build_prompt(structured_resume, quality, missing_info, errors)
        improvements = call_structured(p7["system"], p7["user"], max_tokens=3000)

        # ---- 4. Deterministic overall score ------------------------------------
        overall_score = compute_overall_score(
            component_scores=quality.get("component_scores", {}),
            ats_score=ats.get("ats_score", 0),
            consistency_score=errors.get("consistency_score", 0),
        )

        # ---- 5. Final synthesis --------------------------------------------------
        assembled_for_final = {
            "student_info": student_info,
            "overall_score": overall_score,
            "quality": quality,
            "goal_match": goal_match,
            "ats": ats,
            "errors": errors,
            "missing_info": missing_info,
            "improvements": improvements,
        }
        p8 = prompt8_final_report.build_prompt(assembled_for_final)
        final_narrative = call_structured(p8["system"], p8["user"], max_tokens=2000)

    except ValueError as e:
        # Bad/unparseable JSON from the model after retries
        traceback.print_exc()
        return jsonify({"error": f"Analysis failed while processing AI output: {e}"}), 502
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Analysis failed: {e}"}), 500

    # ---- 6. Assemble the final structured report matching the project spec ------
    report = {
        "overall_score": overall_score,
        "goal_match_score": goal_match.get("goal_match_score", 0),
        "student_info": student_info,
        "resume_meta": {
            "page_count": extraction["page_count"],
            "char_count": extraction["char_count"],
        },
        "strengths": quality.get("strengths", []),
        "critical_issues": (
            missing_info.get("definitely_missing", [])
            + [i["item"] for i in quality.get("unnecessary_or_low_value_content", [])]
        ),
        "section_analysis": quality.get("section_analysis", {}),
        "missing_sections": structured_resume.get("missing_sections", []),
        "missing_information": {
            "definitely_missing": missing_info.get("definitely_missing", []),
            "not_detected_extraction_caveat": missing_info.get("not_detected_extraction_caveat", []),
            "unsupported_skill_claims": missing_info.get("unsupported_skill_claims", []),
        },
        "grammar_issues": errors.get("issues", []),
        "consistency_score": errors.get("consistency_score", 0),
        "ats_analysis": ats,
        "goal_match": goal_match,
        "skill_gaps": goal_match.get("missing_or_weak_areas", []),
        "unnecessary_content": quality.get("unnecessary_or_low_value_content", []),
        "improvements": improvements.get("recommendations", {}),
        "rewrite_suggestions": improvements.get("rewrite_suggestions", []),
        "executive_summary": final_narrative.get("executive_summary", ""),
        "final_action_plan": final_narrative.get("final_action_plan", []),
        "scoring_methodology_note": (
            "Overall score = weighted average of Section Completeness (20%), "
            "Content Quality (20%), Achievements & Impact (15%), Skills Relevance/"
            "Depth (15%), ATS Readiness (15%), and Consistency/Error-free-ness (15%). "
            "See docs/SCORING_METHODOLOGY.md."
        ),
    }

    return jsonify(report)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
