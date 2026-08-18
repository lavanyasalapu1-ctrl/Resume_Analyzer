/* ============================================================
   Resume Case File — frontend logic
   Talks to the Flask backend at API_BASE (/api/analyze).
   ============================================================ */

const API_BASE = window.RESUME_ANALYZER_API_BASE || "http://localhost:5000";

let studentInfo = {};
let selectedFile = null;
let reportData = null;

// ---------- Screen navigation ----------
function showScreen(id) {
  document.querySelectorAll(".screen").forEach(s => s.classList.remove("active"));
  document.getElementById(id).classList.add("active");
}

// ---------- Step 1: Intake form ----------
const intakeForm = document.getElementById("intake-form");
intakeForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const fd = new FormData(intakeForm);
  studentInfo = Object.fromEntries(fd.entries());
  document.getElementById("masthead-meta").textContent = `Subject: ${studentInfo.name || "Unnamed"}`;
  showScreen("screen-upload");
});

// ---------- Step 2: Upload ----------
const dropzone = document.getElementById("dropzone");
const fileInput = document.getElementById("file-input");
const dropzoneFile = document.getElementById("dropzone-file");
const submitBtn = document.getElementById("submit-analysis");
const uploadError = document.getElementById("upload-error");

dropzone.addEventListener("click", () => fileInput.click());
dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("drag"); });
dropzone.addEventListener("dragleave", () => dropzone.classList.remove("drag"));
dropzone.addEventListener("drop", (e) => {
  e.preventDefault();
  dropzone.classList.remove("drag");
  if (e.dataTransfer.files.length) handleFile(e.dataTransfer.files[0]);
});
fileInput.addEventListener("change", () => {
  if (fileInput.files.length) handleFile(fileInput.files[0]);
});

function handleFile(file) {
  uploadError.textContent = "";
  if (file.type !== "application/pdf" && !file.name.toLowerCase().endsWith(".pdf")) {
    uploadError.textContent = "Please upload a PDF file.";
    return;
  }
  if (file.size > 8 * 1024 * 1024) {
    uploadError.textContent = "File is larger than 8MB.";
    return;
  }
  selectedFile = file;
  dropzoneFile.textContent = `Selected: ${file.name} (${(file.size / 1024).toFixed(0)} KB)`;
  submitBtn.disabled = false;
}

document.getElementById("back-to-intake").addEventListener("click", () => showScreen("screen-intake"));

document.getElementById("submit-analysis").addEventListener("click", async () => {
  if (!selectedFile) return;
  showScreen("screen-loading");
  cycleLoadingLines();

  const fd = new FormData();
  Object.entries(studentInfo).forEach(([k, v]) => fd.append(k, v));
  fd.append("resume", selectedFile);

  try {
    const res = await fetch(`${API_BASE}/api/analyze`, { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Analysis failed.");
    }
    reportData = data;
    renderReport(data);
    showScreen("screen-report");
  } catch (err) {
    showScreen("screen-upload");
    uploadError.textContent = err.message || "Something went wrong. Please try again.";
  }
});

function cycleLoadingLines() {
  const lines = [
    "Reading your resume…",
    "Structuring sections…",
    "Scoring quality & achievements…",
    "Comparing against your target role…",
    "Checking ATS readiness…",
    "Scanning for errors & inconsistencies…",
    "Spotting gaps…",
    "Writing your action plan…",
  ];
  let i = 0;
  const el = document.getElementById("loading-line");
  const interval = setInterval(() => {
    if (!document.getElementById("screen-loading").classList.contains("active")) {
      clearInterval(interval);
      return;
    }
    i = (i + 1) % lines.length;
    el.textContent = lines[i];
  }, 1600);
}

document.getElementById("new-analysis").addEventListener("click", () => {
  selectedFile = null;
  dropzoneFile.textContent = "";
  submitBtn.disabled = true;
  intakeForm.reset();
  showScreen("screen-intake");
});

document.getElementById("print-report").addEventListener("click", () => window.print());

// ---------- Privacy dialog ----------
const privacyDialog = document.getElementById("privacy-dialog");
document.getElementById("privacy-link").addEventListener("click", () => privacyDialog.showModal());
document.getElementById("close-privacy").addEventListener("click", () => privacyDialog.close());

// ---------- Tabs ----------
document.getElementById("folder-tabs").addEventListener("click", (e) => {
  const btn = e.target.closest(".tab");
  if (!btn) return;
  document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
  btn.classList.add("active");
  document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
  document.getElementById(btn.dataset.panel).classList.add("active");
});

// ---------- Helpers ----------
const esc = (s) => (s ?? "").toString()
  .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function statusClass(status) {
  const map = { strong: "status-strong", weak: "status-weak", missing: "status-missing", unnecessary: "status-unnecessary" };
  return map[status] || "status-weak";
}

// ---------- Report rendering ----------
function renderReport(data) {
  const body = document.getElementById("report-body");
  body.innerHTML = `
    ${renderOverviewPanel(data)}
    ${renderSectionsPanel(data)}
    ${renderGoalPanel(data)}
    ${renderAtsPanel(data)}
    ${renderErrorsPanel(data)}
    ${renderImprovePanel(data)}
    ${renderRewritesPanel(data)}
  `;
  document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
  document.querySelector('.tab[data-panel="panel-overview"]').classList.add("active");
  document.getElementById("panel-overview").classList.add("active");
  document.getElementById("masthead-meta").textContent =
    `Subject: ${esc(data.student_info?.name || "Unnamed")} — Score ${data.overall_score}/100`;
}

function renderOverviewPanel(d) {
  const strengths = (d.strengths || []).map(s => `<div class="item-card strength">${esc(s)}</div>`).join("")
    || `<p class="empty-note">No strengths returned.</p>`;
  const issues = (d.critical_issues || []).slice(0, 6).map(s => `<div class="item-card issue">${esc(s)}</div>`).join("")
    || `<p class="empty-note">No critical issues flagged.</p>`;

  return `
  <div class="panel active" id="panel-overview">
    <div class="overview-top">
      <div class="score-stamp">
        <span class="num">${d.overall_score ?? "—"}</span>
        <span class="denom">/ 100</span>
        <span class="label">Overall</span>
      </div>
      <div class="overview-summary">
        <h2>${esc(d.student_info?.name || "Your")} resume, reviewed for ${esc(d.student_info?.target_role || "your target role")}</h2>
        <p>${esc(d.executive_summary || "")}</p>
        <div class="chip-row">
          <span class="chip amber">Goal match ${d.goal_match_score ?? "—"}%</span>
          <span class="chip sage">ATS ${d.ats_analysis?.ats_score ?? "—"}/100</span>
          <span class="chip clay">Consistency ${d.consistency_score ?? "—"}/100</span>
        </div>
      </div>
    </div>

    <div class="two-col">
      <div>
        <p class="subhead">Strengths</p>
        <div class="card-list">${strengths}</div>
      </div>
      <div>
        <p class="subhead">Key problems</p>
        <div class="card-list">${issues}</div>
      </div>
    </div>

    ${renderFinalActionPlan(d)}
    <p class="empty-note" style="margin-top:22px;">${esc(d.scoring_methodology_note || "")}</p>
  </div>`;
}

function renderFinalActionPlan(d) {
  const items = d.final_action_plan || [];
  if (!items.length) return "";
  return `
    <p class="subhead">Final action plan</p>
    <ol class="priority-list">
      ${items.map(i => `<li>${esc(i)}</li>`).join("")}
    </ol>`;
}

function renderSectionsPanel(d) {
  const analysis = d.section_analysis || {};
  const rows = Object.entries(analysis).map(([key, val]) => `
    <div class="section-row">
      <div class="section-name">${esc(key.replace(/_/g, " "))}</div>
      <div class="section-note">${esc(val.notes || "")}</div>
      <span class="status-pill ${statusClass(val.status)}">${esc(val.status || "n/a")}</span>
    </div>
  `).join("") || `<p class="empty-note">No section analysis returned.</p>`;

  const missingSections = (d.missing_sections || []).map(s => `<span class="tag gap">${esc(s)}</span>`).join("");
  const definitelyMissing = (d.missing_information?.definitely_missing || []).map(s => `<div class="item-card issue">${esc(s)}</div>`).join("");
  const caveats = (d.missing_information?.not_detected_extraction_caveat || []).map(s => `<div class="item-card note">${esc(s)}</div>`).join("");
  const unsupported = (d.missing_information?.unsupported_skill_claims || []).map(s =>
    `<div class="item-card note"><strong>${esc(s.skill)}:</strong> ${esc(s.issue)}</div>`).join("");

  return `
  <div class="panel" id="panel-sections">
    <p class="subhead">Section-by-section</p>
    <div>${rows}</div>

    ${missingSections ? `<p class="subhead">Missing sections</p><div class="tag-row">${missingSections}</div>` : ""}

    <p class="subhead">Definitely missing</p>
    <div class="card-list">${definitelyMissing || `<p class="empty-note">Nothing flagged as definitely missing.</p>`}</div>

    ${caveats ? `<p class="subhead">Possibly missed by extraction (uncertain)</p><div class="card-list">${caveats}</div>` : ""}
    ${unsupported ? `<p class="subhead">Skills claimed without supporting evidence</p><div class="card-list">${unsupported}</div>` : ""}
  </div>`;
}

function renderGoalPanel(d) {
  const gm = d.goal_match || {};
  const pct = d.goal_match_score ?? gm.goal_match_score ?? 0;
  const strong = (gm.strong_matches || []).map(s => `<span class="tag good">${esc(s)}</span>`).join("") || `<p class="empty-note">None identified.</p>`;
  const weak = (gm.missing_or_weak_areas || []).map(s => `<span class="tag gap">${esc(s)}</span>`).join("") || `<p class="empty-note">None identified.</p>`;

  return `
  <div class="panel" id="panel-goal">
    <p class="subhead">Target role: ${esc(gm.target_role || d.student_info?.target_role || "")}</p>
    <div class="match-bar-wrap">
      <span class="match-pct">${pct}% match</span>
      <div class="match-bar-track"><div class="match-bar-fill" style="width:${pct}%"></div></div>
    </div>
    <p style="font-size:14px; line-height:1.65; color:var(--ink-soft);">${esc(gm.match_explanation || "")}</p>

    <p class="subhead">Strong matches</p>
    <div class="tag-row">${strong}</div>

    <p class="subhead">Missing / weak areas</p>
    <div class="tag-row">${weak}</div>

    ${gm.honest_gap_recommendation ? `<div class="item-card note" style="margin-top:18px;">${esc(gm.honest_gap_recommendation)}</div>` : ""}
  </div>`;
}

function renderAtsPanel(d) {
  const ats = d.ats_analysis || {};
  const positives = (ats.positive_factors || []).map(s => `<div class="item-card strength">${esc(s)}</div>`).join("") || `<p class="empty-note">None listed.</p>`;
  const risks = (ats.risk_factors || []).map(s => `<div class="item-card issue">${esc(s)}</div>`).join("") || `<p class="empty-note">None listed.</p>`;
  const keywords = (ats.missing_keywords || []).map(s => `<span class="tag gap">${esc(s)}</span>`).join("");

  return `
  <div class="panel" id="panel-ats">
    <div class="overview-top" style="grid-template-columns:auto 1fr;">
      <div class="score-stamp" style="width:100px;height:100px;">
        <span class="num" style="font-size:28px;">${ats.ats_score ?? "—"}</span>
        <span class="denom">/ 100</span>
        <span class="label">ATS</span>
      </div>
      <p style="font-size:13px; color:var(--ink-soft); font-style:italic;">${esc(ats.disclaimer || "ATS behavior varies by employer and vendor.")}</p>
    </div>
    <div class="two-col">
      <div><p class="subhead">Positive factors</p><div class="card-list">${positives}</div></div>
      <div><p class="subhead">Risk factors</p><div class="card-list">${risks}</div></div>
    </div>
    ${keywords ? `<p class="subhead">Missing keywords for this role</p><div class="tag-row">${keywords}</div>` : ""}
  </div>`;
}

function renderErrorsPanel(d) {
  const issues = d.grammar_issues || [];
  const rows = issues.map(i => `
    <div class="item-card issue">
      <span class="status-pill status-weak" style="margin-bottom:6px; display:inline-block;">${esc(i.type)}</span><br>
      <strong>“${esc(i.excerpt)}”</strong><br>
      <span style="color:var(--ink-soft);">${esc(i.explanation)}</span><br>
      <span style="color:var(--sage); font-weight:600;">Fix: ${esc(i.suggested_fix)}</span>
    </div>`).join("") || `<p class="empty-note">No issues flagged.</p>`;

  const unnecessary = (d.unnecessary_content || []).map(u =>
    `<div class="item-card note"><strong>${esc(u.item)}</strong><br><span style="color:var(--ink-soft);">${esc(u.why_unnecessary)}</span></div>`
  ).join("");

  return `
  <div class="panel" id="panel-errors">
    <p class="subhead">Consistency score: ${d.consistency_score ?? "—"}/100</p>
    <div class="card-list">${rows}</div>
    ${unnecessary ? `<p class="subhead">Over-sharing / low-value content</p><div class="card-list">${unnecessary}</div>` : ""}
  </div>`;
}

function renderImprovePanel(d) {
  const imp = d.improvements || {};
  const block = (title, cls, items) => (items && items.length) ? `
    <div class="priority-block">
      <span class="priority-title ${cls}">${title}</span>
      <ol class="priority-list">${items.map(i => `<li>${esc(i)}</li>`).join("")}</ol>
    </div>` : "";

  return `
  <div class="panel" id="panel-improve">
    ${block("High priority", "high", imp.high_priority)}
    ${block("Medium priority", "medium", imp.medium_priority)}
    ${block("Low priority", "low", imp.low_priority)}
    ${(!imp.high_priority && !imp.medium_priority && !imp.low_priority) ? `<p class="empty-note">No recommendations returned.</p>` : ""}
  </div>`;
}

function renderRewritesPanel(d) {
  const items = d.rewrite_suggestions || [];
  const cards = items.map(r => `
    <div class="rewrite-card">
      <span class="rewrite-section-tag">${esc(r.section || "Section")}</span>
      <div class="rewrite-row">
        <div class="rewrite-box before"><span class="rw-label">Original</span>${esc(r.original)}</div>
        <div class="rewrite-box after"><span class="rw-label">Suggested</span>${esc(r.suggested)}</div>
      </div>
      ${r.note ? `<p class="rewrite-note">${esc(r.note)}</p>` : ""}
    </div>`).join("") || `<p class="empty-note">No rewrite suggestions returned.</p>`;

  return `<div class="panel" id="panel-rewrites">${cards}</div>`;
}
