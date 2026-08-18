# AI-Powered Resume Analyzer & Career Resume Coach

A resume review tool that takes a student's career goal + a PDF resume and returns a
structured, professional review: an overall score, section-by-section analysis, a
goal-match percentage against the student's target role, ATS readiness, grammar/error
detection, missing-information detection, prioritized recommendations, and rewrite
suggestions for weak bullet points.

Built for the "AI-Powered Resume Analyzer & Career Resume Coach" optional advanced
project brief.

## What's in this repo

```
resume-analyzer/
├── backend/                   Flask API + AI analysis pipeline
│   ├── app.py                 Main server / orchestrates the 8-prompt pipeline
│   ├── pdf_utils.py           PDF validation & text extraction
│   ├── ai_client.py           Gemini API wrapper (JSON-safe parsing + retry)
│   ├── scoring.py             Deterministic overall-score formula
│   ├── evaluate.py            Batch-runs all test resumes through the API
│   ├── prompts/               The 8-prompt library (one file per prompt)
│   ├── requirements.txt
│   └── .env.example
├── frontend/                  Plain HTML/CSS/JS client ("Resume Case File" UI)
│   ├── index.html
│   ├── style.css
│   └── script.js
├── test_resumes/              5 test PDFs covering different student situations
└── docs/
    ├── SCORING_METHODOLOGY.md How the Overall Score is calculated (not arbitrary)
    ├── PRIVACY_SECURITY.md    What happens to an uploaded resume, step by step
    └── EVALUATION_REPORT.md   Test set, evaluation criteria, and results template
```

## How it works (student journey)

1. Student fills in career info (target role, industry, goal, experience level, etc.)
2. Student uploads their resume as a PDF
3. Backend validates + extracts the resume text
4. An 8-step prompt pipeline analyzes it (see `backend/prompts/`):
   1. **Extraction & Structuring** — turns raw text into structured JSON
   2. **Quality Analysis** — per-section quality + the four component scores used in
      the overall-score formula
   3. **Career Goal Matching** — compares resume content to the student's target role
   4. **ATS Analysis** — structural ATS-readiness check (with an explicit disclaimer)
   5. **Error Detection** — grammar, formatting, and consistency issues
   6. **Missing Information Detection** — "definitely missing" vs. "not detected /
      extraction uncertain," plus unsupported skill claims
   7. **Content Improvement** — prioritized recommendations + before/after rewrites
   8. **Final Report Generation** — synthesizes everything into a short executive
      summary and a 3-step action plan
5. `scoring.py` combines the component scores into one deterministic Overall Score
   (see `docs/SCORING_METHODOLOGY.md` for the exact formula)
6. The frontend renders everything as a tabbed "case file" report

## Setup

### Prerequisites
- Python 3.10+
- A Google Gemini API key ([aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey) — free tier available)

### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# then edit .env and set GEMINI_API_KEY=...

python app.py
# Server runs on http://localhost:5000
```

### 2. Frontend

The frontend is static HTML/CSS/JS — no build step. Simplest option:

```bash
cd frontend
python -m http.server 8080
# Open http://localhost:8080
```

By default the frontend calls the backend at `http://localhost:5000`. To point it at
a different backend URL (e.g. when deployed), set this before `script.js` loads, e.g.
add to `index.html`:

```html
<script>window.RESUME_ANALYZER_API_BASE = "https://your-backend-url.com";</script>
<script src="script.js"></script>
```

### 3. Try it with the included test resumes

Use any PDF in `/test_resumes` to try the full flow without needing your own resume.
`resume5_missing_sections_sparse.pdf` is a good one to see the "missing information"
and "unsupported skill claims" features in action.

### 4. Run the evaluation suite

```bash
cd backend
python app.py            # terminal 1
python evaluate.py       # terminal 2 - runs all 5 test resumes, saves JSON reports
```

See `docs/EVALUATION_REPORT.md` for the full evaluation methodology and criteria.

## Data & privacy

Uploaded PDFs are read in-memory, converted to text, and then discarded — nothing is
written to disk or a database by this reference implementation. Full details in
`docs/PRIVACY_SECURITY.md`.

## Design notes

- **No single giant prompt.** Each of the 8 prompts has one clearly scoped job and
  its own schema, so failures are isolated and outputs are easy to reason about (see
  `backend/prompts/`).
- **Structured output everywhere.** Every prompt returns JSON matching a fixed schema;
  `claude_client.call_structured()` strips stray code fences and retries once if the
  model returns malformed JSON, so the frontend can always render predictably.
- **The AI never invents facts.** Prompts 1, 6, and 7 explicitly forbid fabricating
  experience, metrics, or technologies not present in the source resume — this is
  enforced through instructions and spot-checked in `docs/EVALUATION_REPORT.md`.
- **The score is a formula, not a guess.** See `docs/SCORING_METHODOLOGY.md`.

## Known limitations / next steps

- No persistent storage: students can't revisit a past report (by design, for
  privacy — see `docs/PRIVACY_SECURITY.md` for how to add this safely if desired).
- No authentication — anyone with API access to the backend can call `/api/analyze`,
  so add auth and rate limiting before any public deployment.
- The 8 sequential API calls per analysis take roughly 30-90 seconds depending on
  model latency; there is currently no caching or parallelization across independent
  prompts.
- Bonus features from the brief (JD-vs-resume comparison, downloadable PDF report,
  resume builder, LinkedIn optimization) are not implemented in this version — the
  prompt architecture and report schema were designed to make them straightforward
  to add as additional prompt modules.
