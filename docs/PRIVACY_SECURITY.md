# Privacy & Security

Resumes contain personal information (name, contact details, education, work
history), so this project treats every upload carefully.

## What happens to an uploaded resume, step by step

1. The PDF is uploaded via `multipart/form-data` directly to the Flask backend's
   `/api/analyze` endpoint. It is **never written to disk** — it is read into memory
   (`file.read()`) and processed from a bytes buffer.
2. `pdf_utils.validate_pdf_bytes()` checks the file signature, size, page count, and
   encryption status **before** any parsing library touches the content.
3. `pdf_utils.extract_text_from_pdf()` extracts plain text from the in-memory bytes.
4. The raw PDF bytes are explicitly deleted (`del file_bytes`) immediately after text
   extraction succeeds — the binary file itself never reaches the AI pipeline or any
   storage layer.
5. Only the **extracted text** and the student's typed intake-form answers are sent to
   the Anthropic API for analysis, over HTTPS.
6. The analysis result is returned directly in the HTTP response to the browser. It is
   **not saved** in a database, log file, or cache by this reference implementation.
7. Nothing about the resume is used to train any model — this project makes stateless
   API calls per request.

## Validation & abuse protections

| Protection | Where | Why |
|---|---|---|
| File-type validation | `pdf_utils.validate_pdf_bytes` | Checks the actual `%PDF-` file signature, not just the filename/extension, so a renamed non-PDF file is rejected. |
| File-size limit | `app.config["MAX_CONTENT_LENGTH"]` + `validate_pdf_bytes` | Defaults to 8MB; blocks oversized/malicious uploads before they're fully processed. |
| Page-count sanity check | `pdf_utils.validate_pdf_bytes` | Resumes with more than 15 pages are rejected — an unusual resume length is a signal of a wrong or malicious file. |
| Encrypted-PDF rejection | `pdf_utils.validate_pdf_bytes` | Password-protected PDFs are rejected with a clear message rather than attempting to bypass encryption. |
| Extraction-confidence check | `pdf_utils.extract_text_from_pdf` | If fewer than 200 characters of text are extracted (e.g. a scanned image PDF), the system tells the student instead of generating a misleading analysis on empty input. |
| CORS | `flask-cors` on the Flask app | Restricts which origins can call the API in production (configure `CORS(app, origins=[...])` for your deployed frontend domain). |

## What we deliberately do NOT do

- We do not persist uploaded resumes or extracted text anywhere.
- We do not log resume content to the console/server logs in production use
  (the `debug=True` traceback prints in `app.py` are for local development only —
  disable `debug` and route errors to a proper logger before deploying).
- We do not share resume content with any third party other than the configured AI
  provider (Anthropic), which is required to perform the analysis itself.

## Recommendations if you deploy this beyond local/demo use

- Terminate TLS (HTTPS) in front of the Flask app (e.g. via a reverse proxy).
- Set `CORS(app, origins=["https://your-deployed-frontend.com"])` instead of the
  permissive default used for local development.
- Add rate limiting (e.g. `flask-limiter`) to the `/api/analyze` endpoint to prevent
  abuse of your AI API quota.
- If you choose to add persistence (e.g. so students can revisit past reports), store
  only the structured JSON report — not the raw PDF — and give students a way to
  delete their data.
