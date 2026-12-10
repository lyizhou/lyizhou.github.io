/* FreightDoc Guard — zero-backend static demo. No frameworks, no external requests. */

"use strict";

const $ = (id) => document.getElementById(id);
const DOC_SHORT = { bol: "BOL", ci: "Invoice", pl: "Packing List" };
const DOC_CODE = { bol: "BOL", ci: "CI", pl: "PL" };
const PILOT_EMAIL = "yiouliu2333@gmail.com";

const FIELD_INFO = [
  ["shipper", "Shipper", "HIGH", "Legal entity must match across all three documents before export clearance."],
  ["consignee", "Consignee", "CRITICAL", "Identity mismatch is a leading cause of customs holds and release refusal."],
  ["bl_number", "B/L Number", "CRITICAL", "Ties the cargo to the manifest and the release instruction."],
  ["container_no", "Container No.", "CRITICAL", "Drives terminal, VGM and Customs matching; one digit is enough to stop release."],
  ["port_of_loading", "Port of Loading", "CRITICAL", "Anchors the export declaration and the importer's ISF filing."],
  ["port_of_discharge", "Port of Discharge", "CRITICAL", "Wrong routing means redelivery, demurrage and a missed delivery window."],
  ["carton_count", "Carton Count", "HIGH", "Count mismatch invites inspection and complicates insurance claims."],
  ["gross_weight_kg", "Gross Weight", "HIGH", "VGM mismatch can stop loading, force restow or trigger a re-weigh."],
  ["net_weight_kg", "Net Weight", "HIGH", "Flags the entry for verification and delays release."],
  ["hs_code", "HS Code", "CRITICAL", "Changes duty treatment and can trigger reclassification or penalties."],
  ["declared_value_usd", "Declared Value", "CRITICAL", "A valuation red flag; penalties can exceed the duty difference."],
  ["incoterms", "Incoterms", "HIGH", "Shifts freight and insurance liability between buyer and seller."],
];

const SAMPLE_FILES = [
  "ship1_electronics_la_bol.png",
  "ship1_electronics_la_ci.png",
  "ship1_electronics_la_pl.png",
  "ship2_autoparts_rotterdam_bol.png",
  "ship2_autoparts_rotterdam_ci.png",
  "ship2_autoparts_rotterdam_pl.png",
];

const GPSR_CHECKLIST = [
  ["eu_responsible_person", "EU responsible person"],
  ["ce_marking", "CE marking & declaration of conformity"],
  ["test_report", "Test report validity"],
  ["batch_traceability", "Batch / lot traceability"],
  ["safety_warnings", "Safety warnings & instructions"],
  ["language_coverage", "Language coverage"],
  ["importer", "Importer identification"],
  ["evidence_pack", "Evidence pack completeness"],
];

const SEVERITY_ORDER = { CRITICAL: 3, HIGH: 2, WARNING: 1 };

const state = {
  bundles: [],
  audits: new Map(),
  bundle: null,
  audit: null,
  doc: "bol",
  active: null,
  filter: "ALL",
  showAll: true,
  zoom: 1,
  custom: false,
  heroRendered: false,
  gpsrSample: null,
  gpsrResult: null,
  pilot: null,
  toastTimer: null,
  running: false,
  ready: false,
  samplesReady: false,
  samplesLoaded: 0,
};

/* ------------------------------------------------------------------ */
/* helpers                                                             */
/* ------------------------------------------------------------------ */

function esc(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));
}

function money(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) return "$0";
  return "$" + Math.round(number).toLocaleString("en-US");
}

function docLabel(doc) {
  if (!doc) return "Document";
  return doc.label || DOC_SHORT[doc.id] || doc.id;
}

function showToast(title, text, kind = "ok") {
  const toast = $("toast");
  $("toastTitle").textContent = title;
  $("toastText").textContent = text;
  toast.className = "toast " + kind;
  toast.hidden = false;
  clearTimeout(state.toastTimer);
  state.toastTimer = setTimeout(() => { toast.hidden = true; }, 6000);
}

function setStatus(text, meta = "", mode = "ok") {
  $("statusText").textContent = text;
  $("statusMeta").textContent = meta;
  const line = $("statusLine");
  line.classList.remove("running", "error");
  if (mode === "running") line.classList.add("running");
  if (mode === "error") line.classList.add("error");
}

async function fetchJson(url) {
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) throw new Error(`Could not load ${url} (${response.status})`);
  return response.json();
}

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function bboxIsValid(bbox) {
  return Array.isArray(bbox) && bbox.length === 4 && bbox.every((n) => Number.isFinite(Number(n)))
    && Number(bbox[2]) > 0 && Number(bbox[3]) > 0;
}

function isObject(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

/* ------------------------------------------------------------------ */
/* coverage + sample preload                                           */
/* ------------------------------------------------------------------ */

function renderCoverage() {
  const grid = $("coverageGrid");
  grid.innerHTML = FIELD_INFO.map(([key, label, severity, copy], index) => `
    <article class="coverage-item">
      <div class="cov-top">
        <span class="cov-num">${String(index + 1).padStart(2, "0")}</span>
        <span class="cov-sev ${severity === "HIGH" ? "high" : ""}">${severity}</span>
      </div>
      <h3>${esc(label)}</h3>
      <p>${esc(copy)}</p>
    </article>`).join("");
}

function preloadSamples() {
  state.samplesReady = false;
  return Promise.all(SAMPLE_FILES.map((file) => new Promise((resolve) => {
    const image = new Image();
    image.onload = () => resolve(true);
    image.onerror = () => resolve(false);
    image.src = `samples/${encodeURIComponent(file)}`;
  }))).then((results) => {
    state.samplesLoaded = results.filter(Boolean).length;
    state.samplesReady = true;
  });
}

/* ------------------------------------------------------------------ */
/* bundle loading + audit                                              */
/* ------------------------------------------------------------------ */

async function init() {
  renderCoverage();
  bindEvents();
  preloadSamples();
  try {
    const [bundlePayload, auditPayload, gpsrPayload] = await Promise.all([
      fetchJson("data/bundles.json"),
      fetchJson("data/audits.json"),
      fetchJson("data/gpsr.json"),
    ]);
    state.bundles = bundlePayload.bundles || [];
    (auditPayload.audits || []).forEach((audit) => {
      if (audit && audit.bundle && audit.bundle.id) state.audits.set(audit.bundle.id, audit);
    });
    state.gpsrSample = gpsrPayload.sample || null;
    renderBundleSwitch();
    if (state.bundles.length) {
      await loadBundle(state.bundles[0].id, { autoAudit: true });
    }
    loadGpsrSample({ run: true });
    state.ready = true;
  } catch (error) {
    setStatus("Could not load the static demo data.", String(error.message), "error");
    showToast("Startup error", String(error.message), "warn");
    state.ready = true;
  }
}

function renderBundleSwitch() {
  const wrap = $("bundleSwitch");
  wrap.innerHTML = state.bundles.map((bundle, index) => `
    <button class="bundle-tab${state.bundle && state.bundle.id === bundle.id ? " active" : ""}"
            type="button" role="tab" aria-selected="${state.bundle && state.bundle.id === bundle.id}"
            data-bundle="${esc(bundle.id)}">
      <span class="b-num">SHP-${String(index + 1).padStart(2, "0")}</span>
      <span class="b-title">${esc(bundle.title)}</span>
      <span class="b-lane">${esc(bundle.lane)} · ${esc(bundle.date)}</span>
    </button>`).join("");
  wrap.querySelectorAll(".bundle-tab").forEach((button) => {
    button.addEventListener("click", () => {
      if (state.running) return;
      loadBundle(button.dataset.bundle, { autoAudit: true });
    });
  });
}

async function loadBundle(bundleId, { autoAudit = true } = {}) {
  state.running = false;
  state.custom = false;
  state.pilot = null;
  try {
    const bundle = state.bundles.find((item) => item.id === bundleId);
    if (!bundle) throw new Error(`Unknown bundle ${bundleId}`);
    state.bundle = bundle;
    state.audit = null;
    state.active = null;
    state.doc = (bundle.documents && bundle.documents[0] && bundle.documents[0].id) || "bol";
    state.zoom = 1;
    state.filter = "ALL";
    renderBundleSwitch();
    renderDocTabs();
    renderViewer();
    $("auditSummary").innerHTML = '<div class="summary-empty">Running the three-way audit…</div>';
    $("findings").innerHTML = '<div class="finding-empty">Reconciling fields…</div>';
    if (autoAudit) await runAudit();
  } catch (error) {
    setStatus("Could not load the bundle.", String(error.message), "error");
    showToast("Bundle error", String(error.message), "warn");
  }
}

async function runAudit() {
  if (!state.bundle || state.running) return;
  state.pilot = null;
  state.running = true;
  const button = $("runAudit");
  button.classList.add("is-running");
  button.innerHTML = '<span class="run-icon"></span> Auditing…';
  setStatus("Normalizing 36 field values and comparing 12 fields across 3 documents…", "", "running");
  const overlay = $("scanOverlay");
  if (overlay) overlay.hidden = false;
  const started = performance.now();
  try {
    await delay(520);
    const audit = state.audits.get(state.bundle.id);
    if (!audit) throw new Error("No pre-generated audit is available for this bundle.");
    state.audit = audit;
    state.active = null;
    state.filter = "ALL";
    state.zoom = 1;
    const docs = (state.bundle.documents || []).map((doc) => doc.id);
    if (!docs.includes(state.doc)) state.doc = docs[0] || "bol";
    renderDocTabs();
    renderViewer();
    renderSummary();
    renderFilters();
    renderFindings();
    renderMatrix();
    $("exportRow").hidden = false;
    const summary = state.audit.summary;
    const engineMs = summary.engine_ms < 1 ? "<1" : summary.engine_ms.toFixed(1);
    setStatus(
      `Audit complete · ${summary.discrepancies} discrepancies · ${summary.fields_checked} fields checked`,
      `${engineMs} ms engine · ${Math.round(performance.now() - started)} ms wall clock`,
      "ok"
    );
    if (!state.heroRendered && state.bundles.length && state.bundle.id === state.bundles[0].id) {
      renderHeroProof();
      state.heroRendered = true;
    }
  } catch (error) {
    const current = $("scanOverlay");
    if (current) current.hidden = true;
    setStatus("Audit failed.", String(error.message), "error");
    showToast("Audit failed", String(error.message), "warn");
  } finally {
    state.running = false;
    button.classList.remove("is-running");
    button.innerHTML = '<span class="run-icon"></span> Run 3-Way Audit';
  }
}

/* ------------------------------------------------------------------ */
/* hero proof                                                          */
/* ------------------------------------------------------------------ */

function renderHeroProof() {
  if (!state.bundle || !state.audit) return;
  const bol = (state.bundle.documents || []).find((doc) => doc.id === "bol");
  if (!bol || !bol.file) return;
  $("heroImage").src = `samples/${encodeURIComponent(bol.file)}`;
  const wanted = new Set(["container_no", "carton_count", "gross_weight_kg", "hs_code"]);
  const boxes = [];
  state.audit.discrepancies.forEach((disc) => {
    if (!wanted.has(disc.field)) return;
    const ref = (disc.doc_refs || []).find((item) => item.doc === "bol" && bboxIsValid(item.bbox));
    if (!ref) return;
    const [x, y, w, h] = ref.bbox;
    boxes.push(`
      <div class="pbox ${disc.severity === "CRITICAL" ? "" : "high"}"
           style="left:${x * 100}%;top:${y * 100}%;width:${w * 100}%;height:${h * 100}%">
      </div>`);
  });
  $("heroBoxes").innerHTML = boxes.join("");
  const s = state.audit.summary;
  $("heroVerdict").textContent = s.verdict;
  $("heroVerdictSub").textContent = `${s.by_severity.CRITICAL} critical · ${s.by_severity.HIGH} high · ${s.by_severity.WARNING} warning`;
  $("heroExposure").textContent = money(s.risk_exposure_usd);
  $("heroCaption").textContent =
    `BOL detail · ${boxes.length} of ${s.discrepancies} disputed fields appear on this page; the mismatching value sits on the invoice or packing list. Open the workbench for all three.`;
}

/* ------------------------------------------------------------------ */
/* viewer                                                              */
/* ------------------------------------------------------------------ */

function renderDocTabs() {
  const wrap = $("docTabs");
  if (!state.bundle) {
    wrap.innerHTML = "";
    return;
  }
  const counts = { bol: 0, ci: 0, pl: 0 };
  if (state.audit) {
    state.audit.discrepancies.forEach((disc) => {
      (disc.doc_refs || []).forEach((ref) => {
        if (counts[ref.doc] !== undefined) counts[ref.doc] += 1;
      });
    });
  }
  wrap.innerHTML = (state.bundle.documents || []).map((doc) => `
    <button class="doc-tab${doc.id === state.doc ? " active" : ""}" type="button" role="tab"
            aria-selected="${doc.id === state.doc}" data-doc="${esc(doc.id)}">
      ${esc(docLabel(doc))}
      ${counts[doc.id] ? `<span class="tab-count">${counts[doc.id]}</span>` : ""}
    </button>`).join("");
  wrap.querySelectorAll(".doc-tab").forEach((button) => {
    button.addEventListener("click", () => {
      state.doc = button.dataset.doc;
      state.active = null;
      state.zoom = 1;
      renderDocTabs();
      renderViewer();
      renderFindings();
    });
  });
}

function docImageAvailable(doc) {
  return Boolean(doc && doc.file && state.bundle && state.bundle.synthetic && doc.width && doc.height);
}

function boxesForDoc(doc) {
  if (!state.audit || (!state.showAll && !state.active)) return [];
  const boxes = [];
  state.audit.discrepancies.forEach((disc) => {
    if (!state.showAll && disc.id !== state.active) return;
    if (state.filter !== "ALL" && disc.severity !== state.filter && disc.id !== state.active) return;
    (disc.doc_refs || []).forEach((ref) => {
      if (ref.doc !== doc.id || !bboxIsValid(ref.bbox)) return;
      const [x, y, w, h] = ref.bbox;
      const dim = state.filter !== "ALL" && disc.severity !== state.filter;
      const number = state.audit.discrepancies.findIndex((item) => item.id === disc.id) + 1;
      boxes.push(`
        <div class="doc-box ${disc.severity.toLowerCase()}${ref.mismatch ? "" : " neutral"}${disc.id === state.active ? " active" : ""}${dim ? " dim" : ""}${x > 0.55 ? " flip" : ""}"
             data-id="${esc(disc.id)}" data-doc="${esc(doc.id)}"
             style="left:${x * 100}%;top:${y * 100}%;width:${w * 100}%;height:${h * 100}%"
             title="${esc(disc.label)} — ${esc(ref.raw)}">
          <span class="box-tag">${esc(disc.label)} · ${esc(ref.raw)}</span>
          <span class="box-no">${number}</span>
        </div>`);
    });
  });
  return boxes;
}

function textSheet(doc) {
  const fields = doc.fields || {};
  const activeDisc = state.audit && state.audit.discrepancies.find((item) => item.id === state.active);
  const mismatchFields = new Set();
  if (state.audit) {
    state.audit.discrepancies.forEach((disc) => {
      if ((disc.doc_refs || []).some((ref) => ref.doc === doc.id && ref.mismatch)) mismatchFields.add(disc.field);
    });
  }
  const rows = FIELD_INFO.map(([key, label]) => {
    const entry = fields[key];
    const raw = entry && entry.raw ? entry.raw : null;
    const isMismatch = mismatchFields.has(key);
    const selected = activeDisc && activeDisc.field === key;
    return `
      <div class="td-row${isMismatch ? " mismatch" : ""}${selected ? " selected" : ""}" data-field="${esc(key)}">
        <span class="td-label">${esc(label)}</span>
        <span class="td-value">${raw ? esc(raw) : '<span class="td-missing">not found</span>'}</span>
      </div>`;
  }).join("");
  return `
    <div class="text-doc">
      <div class="doc-title-block">EXTRACTED FIELD SHEET</div>
      <div class="text-doc-head">
        <span class="micro">DOCUMENT · TEXT FIELD SHEET</span>
        <h3>${esc(docLabel(doc))}</h3>
        <span class="micro">No image grounding for this document · values come from the deterministic bundle</span>
      </div>
      ${rows}
    </div>`;
}

function renderViewer() {
  const viewer = $("viewerViewport");
  updateZoomLabel();
  if (!state.bundle) {
    viewer.innerHTML = '<div class="viewer-empty"><span class="micro">NO AUDIT YET</span><p>Run the audit to load the document set.</p></div>';
    return;
  }
  const doc = (state.bundle.documents || []).find((item) => item.id === state.doc) || state.bundle.documents[0];
  const overlay = '<div class="scan-overlay" id="scanOverlay" hidden><div class="scan-line"></div><span class="scan-label">READING FIELDS</span></div>';
  if (!doc) {
    viewer.innerHTML = '<div class="viewer-empty"><span class="micro">NO DOCUMENT</span><p>This bundle has no documents.</p></div>';
    return;
  }

  if (!docImageAvailable(doc)) {
    viewer.innerHTML = textSheet(doc) + overlay;
    $("docMeta").textContent = `${docLabel(doc)} · field sheet · ${Object.keys(doc.fields || {}).length} fields`;
    if (state.active) {
      const row = viewer.querySelector(".td-row.selected");
      if (row) setTimeout(() => row.scrollIntoView({ block: "center", behavior: "smooth" }), 120);
    }
    return;
  }

  const stage = `
    <div class="doc-stage" id="docStage" style="width:${state.zoom * 100}%">
      <img src="samples/${encodeURIComponent(doc.file)}" alt="${esc(docLabel(doc))} scan" draggable="false">
      <div class="doc-boxes">${boxesForDoc(doc).join("")}</div>
    </div>`;
  viewer.innerHTML = stage + overlay;
  const image = viewer.querySelector(".doc-stage img");
  if (image) image.addEventListener("load", () => fitActiveBox(), { once: true });
  const flagged = state.audit
    ? new Set(state.audit.discrepancies
        .filter((disc) => (disc.doc_refs || []).some((ref) => ref.doc === doc.id))
        .map((disc) => disc.field)).size
    : 0;
  $("docMeta").textContent =
    `${docLabel(doc)} · ${doc.width} × ${doc.height} px · ${Object.keys(doc.fields || {}).length} extracted fields · ${flagged} flagged`;
  viewer.querySelectorAll(".doc-box").forEach((box) => {
    box.addEventListener("click", () => selectDiscrepancy(box.dataset.id));
  });
  if (state.active) setTimeout(() => focusBox(state.active), 60);
}

function fitActiveBox() {
  if (state.active) focusBox(state.active);
}

function focusBox(discId) {
  const box = document.querySelector(`.doc-box[data-id="${CSS.escape(discId)}"]`);
  if (!box) return;
  const viewer = $("viewerViewport");
  const viewRect = viewer.getBoundingClientRect();
  const rect = box.getBoundingClientRect();
  const left = viewer.scrollLeft + (rect.left - viewRect.left) - viewer.clientWidth / 2 + rect.width / 2;
  const top = viewer.scrollTop + (rect.top - viewRect.top) - viewer.clientHeight / 2 + rect.height / 2;
  viewer.scrollTo({ left: Math.max(0, left), top: Math.max(0, top), behavior: "smooth" });
  const card = document.querySelector(`.finding-card[data-id="${CSS.escape(discId)}"]`);
  if (card) card.scrollIntoView({ block: "nearest", behavior: "smooth" });
}

function setZoom(zoom) {
  state.zoom = Math.min(2.5, Math.max(1, zoom));
  const stage = $("docStage");
  if (stage) stage.style.width = `${state.zoom * 100}%`;
  updateZoomLabel();
  setTimeout(() => { if (state.active) focusBox(state.active); }, 380);
}

function updateZoomLabel() {
  const label = $("zoomReset");
  if (!label) return;
  label.textContent = state.zoom === 1 ? "1:1" : `${Math.round(state.zoom * 100)}%`;
  label.setAttribute("aria-label", `Reset zoom (currently ${Math.round(state.zoom * 100)}%)`);
}

/* ------------------------------------------------------------------ */
/* summary + findings + matrix                                         */
/* ------------------------------------------------------------------ */

function renderSummary() {
  const wrap = $("auditSummary");
  if (!state.audit) {
    wrap.innerHTML = '<div class="summary-empty">Summary appears after the audit.</div>';
    return;
  }
  const s = state.audit.summary;
  const sev = s.by_severity;
  const total = Math.max(1, sev.CRITICAL + sev.HIGH + sev.WARNING);
  const verdictClass = s.verdict === "HOLD" ? "" : (s.verdict === "REVIEW" ? " review" : " clear");
  wrap.innerHTML = `
    <div class="sum-top">
      <div>
        <div class="sum-verdict${verdictClass}">${esc(s.verdict)}</div>
        <div class="sum-sub">${sev.CRITICAL} critical · ${sev.HIGH} high · ${sev.WARNING} warning</div>
      </div>
      <div class="sum-score">
        <span>READINESS</span>
        <strong>${s.score}<small>/100</small></strong>
      </div>
    </div>
    <div class="sum-metrics">
      <div><span>Est. exposure</span><strong>${money(s.risk_exposure_usd)}</strong></div>
      <div><span>Discrepancies</span><strong>${s.discrepancies} / ${s.fields_checked}</strong></div>
      <div><span>Engine pass</span><strong>${s.engine_ms < 1 ? "<1" : s.engine_ms.toFixed(1)} ms</strong></div>
    </div>
    <div class="sev-bars" title="Severity distribution">
      <i class="c" style="width:${(sev.CRITICAL / total) * 100}%"></i>
      <i class="h" style="width:${(sev.HIGH / total) * 100}%"></i>
      <i class="w" style="width:${(sev.WARNING / total) * 100}%"></i>
    </div>`;
}

function renderFilters() {
  const wrap = $("filters");
  if (!state.audit) {
    wrap.innerHTML = "";
    return;
  }
  const sev = state.audit.summary.by_severity;
  const items = [
    ["ALL", "All", state.audit.summary.discrepancies],
    ["CRITICAL", "Critical", sev.CRITICAL],
    ["HIGH", "High", sev.HIGH],
    ["WARNING", "Warning", sev.WARNING],
  ];
  wrap.innerHTML = items.map(([key, label, count]) => `
    <button class="filter-chip${state.filter === key ? " active" : ""}" type="button" data-filter="${key}">
      ${label}<b>${count}</b>
    </button>`).join("");
  wrap.querySelectorAll(".filter-chip").forEach((button) => {
    button.addEventListener("click", () => {
      state.filter = button.dataset.filter;
      renderFilters();
      renderFindings();
      renderViewer();
    });
  });
}

function renderFindings() {
  const wrap = $("findings");
  if (!state.audit) return;
  const docs = state.bundle.documents || [];
  let items = state.audit.discrepancies;
  if (state.filter !== "ALL") items = items.filter((disc) => disc.severity === state.filter);
  if (!items.length) {
    if (!state.audit.discrepancies.length) {
      wrap.innerHTML = '<div class="finding-clear">All compared fields align across BOL, invoice and packing list. This set is clear for the next control step.</div>';
    } else {
      wrap.innerHTML = '<div class="finding-empty">No findings at this severity. Switch the filter to see the rest.</div>';
    }
    return;
  }
  wrap.innerHTML = items.map((disc) => {
    const number = state.audit.discrepancies.findIndex((item) => item.id === disc.id) + 1;
    const refs = disc.doc_refs || [];
    const values = docs.map((doc) => {
      const value = disc.values && disc.values[doc.id];
      const ref = refs.find((item) => item.doc === doc.id);
      if (!value || !value.present) {
        return `<div class="fc-value missing"><span>${esc(DOC_CODE[doc.id] || doc.id)}</span><code>missing</code></div>`;
      }
      return `<div class="fc-value${ref && ref.mismatch ? " mismatch" : ""}">
        <span>${esc(DOC_CODE[doc.id] || doc.id)}</span><code title="${esc(value.raw)}">${esc(value.raw)}</code>
      </div>`;
    }).join("");
    return `
      <article class="finding-card ${disc.severity.toLowerCase()}${disc.id === state.active ? " active" : ""}"
               data-id="${esc(disc.id)}" tabindex="0" role="button"
               aria-label="${esc(disc.severity)}: ${esc(disc.label)}">
        <div class="fc-head">
          <span class="fc-index">#${number}</span>
          <span class="sev-chip ${disc.severity.toLowerCase()}">${esc(disc.severity)}</span>
          <h4>${esc(disc.label)}</h4>
          <button class="fc-locate" type="button" data-locate="${esc(disc.id)}">Locate ↗</button>
        </div>
        <p class="fc-detail">${esc(disc.note || disc.detail)}</p>
        <div class="fc-values">${values}</div>
        <div class="fc-foot">
          <span>${esc(disc.kind.replace(/_/g, " "))} · ${Math.round((disc.confidence || 0) * 100)}% confidence</span>
          <span class="fc-risk">est. ${money(disc.estimated_risk_usd)}</span>
        </div>
        <p class="fc-action">${esc(disc.recommended_action)}</p>
      </article>`;
  }).join("");

  wrap.querySelectorAll(".finding-card").forEach((card) => {
    card.addEventListener("click", (event) => {
      if (event.target.closest("[data-locate]")) return;
      selectDiscrepancy(card.dataset.id);
    });
    card.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        selectDiscrepancy(card.dataset.id);
      }
    });
  });
  wrap.querySelectorAll("[data-locate]").forEach((button) => {
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      selectDiscrepancy(button.dataset.locate);
    });
  });
}

function renderMatrix() {
  const wrap = $("matrix");
  if (!state.audit) return;
  const docs = state.bundle.documents || [];
  const rows = state.audit.field_matrix.map((row) => {
    const disc = state.audit.discrepancies.find((item) => item.id === row.discrepancy_id);
    const mismatchedDocs = new Set((disc ? disc.doc_refs : []).filter((ref) => ref.mismatch).map((ref) => ref.doc));
    const cells = docs.map((doc) => {
      const cell = row.values[doc.id] || {};
      if (!cell.present) {
        return `<td class="${row.status === "missing" ? "mismatch" : ""}"><span class="m-val missing">missing</span></td>`;
      }
      const flag = mismatchedDocs.has(doc.id);
      return `<td class="${flag ? "mismatch" : ""}"><span class="m-val" title="${esc(cell.raw)}">${esc(cell.raw)}</span></td>`;
    }).join("");
    return `
      <tr ${row.discrepancy_id ? `data-discrepancy="${esc(row.discrepancy_id)}"` : ""}>
        <td class="f-name">${esc(row.label)}</td>
        ${cells}
        <td><span class="m-status ${esc(row.status)}">${esc(row.status)}</span></td>
      </tr>`;
  }).join("");
  wrap.innerHTML = `
    <table class="matrix">
      <thead><tr><th>Field</th>${docs.map((doc) => `<th>${esc(docLabel(doc))}</th>`).join("")}<th>Status</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
  wrap.querySelectorAll("tr[data-discrepancy]").forEach((row) => {
    row.addEventListener("click", () => selectDiscrepancy(row.dataset.discrepancy));
  });
}

function selectDiscrepancy(id) {
  if (!state.audit) return;
  const disc = state.audit.discrepancies.find((item) => item.id === id);
  if (!disc) return;
  if (state.active === id) {
    state.active = null;
    state.zoom = 1;
    renderViewer();
    renderFindings();
    return;
  }
  state.active = id;
  if (state.filter !== "ALL" && disc.severity !== state.filter) state.filter = "ALL";
  const refs = (disc.doc_refs || []).filter((ref) => ref.mismatch);
  const fallbackRefs = refs.length ? refs : (disc.doc_refs || []);
  const current = fallbackRefs.find((ref) => ref.doc === state.doc);
  const chosen = current || fallbackRefs.find((ref) => ref.bbox) || fallbackRefs[0];
  if (chosen) state.doc = chosen.doc;
  state.zoom = Math.max(state.zoom, 1.55);
  renderDocTabs();
  renderViewer();
  renderFilters();
  renderFindings();
  setTimeout(() => {
    const doc = (state.bundle.documents || []).find((d) => d.id === state.doc) || {};
    if (docImageAvailable(doc)) focusBox(id);
  }, 440);
}

function bindViewerEvents() {
  $("showAll").addEventListener("change", (event) => {
    state.showAll = event.target.checked;
    renderViewer();
  });
  $("zoomIn").addEventListener("click", () => setZoom(state.zoom + 0.25));
  $("zoomOut").addEventListener("click", () => setZoom(state.zoom - 0.25));
  $("zoomReset").addEventListener("click", () => { state.zoom = 1; renderViewer(); });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && state.active) {
      state.active = null;
      state.zoom = 1;
      renderViewer();
      renderFindings();
    }
  });
}

/* ------------------------------------------------------------------ */
/* static upload preflight                                             */
/* ------------------------------------------------------------------ */

function countFields(bundle) {
  let present = 0;
  let missing = 0;
  (bundle.documents || []).forEach((doc) => {
    FIELD_INFO.forEach(([key]) => {
      const entry = (doc.fields || {})[key];
      if (entry && entry.raw) present += 1;
      else missing += 1;
    });
  });
  return { present, missing };
}

function pilotMailto(pilot) {
  const subject = "Free 5-shipment accuracy test";
  const body = pilot.kind === "json"
    ? `Hi 2ThetaLab,\n\nI tested the static FreightDoc Guard demo and would like the free 5-shipment accuracy test.\n\nMy JSON bundle: ${pilot.bundle.title || pilot.bundle.id || "uploaded bundle"}\nDocuments: ${(pilot.bundle.documents || []).length}\nField values present: ${pilot.present}\n\nI can send five redacted shipments for a full field-level report.\n`
    : `Hi 2ThetaLab,\n\nI tested the static FreightDoc Guard demo and would like the free 5-shipment accuracy test.\n\nFiles: ${pilot.files.join(", ")}\n\nI can send five redacted shipments for a full field-level report.\n`;
  return `mailto:${PILOT_EMAIL}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
}

function renderPilot() {
  const pilot = state.pilot;
  if (!pilot) return;
  const facts = pilot.kind === "json"
    ? [["Documents", pilot.documentCount], ["Values present", pilot.present], ["Values missing", pilot.missing]]
    : [["Files received", pilot.files.length], ["Static mode", "No OCR"], ["Next step", "5 free audits"]];
  const heading = pilot.kind === "json" ? "JSON bundle received — client-side preflight" : "Files received — static handoff";
  const copy = pilot.kind === "json"
    ? "This public page audits the two built-in bundles with pre-generated engine output. Your JSON structure is valid; for a full 12-field audit with pixel evidence, send up to five redacted shipments and we will return the field-level report within 24 hours."
    : "This zero-server demo does not upload or OCR customer files. Send up to five redacted shipments and we will return a full 12-field audit with exact source boxes within 24 hours.";
  $("auditSummary").innerHTML = `
    <div class="sum-top">
      <div>
        <div class="sum-verdict review">PREFLIGHT</div>
        <div class="sum-sub">${pilot.kind === "json" ? `${pilot.documentCount} documents · 12-field schema` : `${pilot.files.length} file(s) · no server upload`}</div>
      </div>
      <div class="sum-score"><span>MODE</span><strong>STATIC</strong></div>
    </div>
    <div class="sum-metrics">
      ${facts.map(([label, value]) => `<div><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`).join("")}
    </div>`;
  $("filters").innerHTML = "";
  $("findings").innerHTML = `
    <article class="pilot-card">
      <h4>${esc(heading)}</h4>
      <p>${esc(copy)}</p>
      <div class="pilot-facts">
        ${facts.map(([label, value]) => `<div><span>${esc(label)}</span><strong>${esc(value)}</strong></div>`).join("")}
      </div>
      <a class="btn btn-primary btn-small" href="${esc(pilotMailto(pilot))}">Request the free 5-shipment test →</a>
      <p class="pilot-note">No file leaves this browser. Attach redacted documents to the email only if you choose to.</p>
    </article>`;
  $("exportRow").hidden = true;

  if (pilot.kind === "json" && pilot.bundle) {
    const docs = pilot.bundle.documents || [];
    const rows = FIELD_INFO.map(([key, label]) => {
      const cells = docs.map((doc) => {
        const entry = (doc.fields || {})[key];
        return `<td><span class="m-val${entry && entry.raw ? "" : " missing"}">${entry && entry.raw ? esc(entry.raw) : "missing"}</span></td>`;
      }).join("");
      return `<tr><td class="f-name">${esc(label)}</td>${cells}<td><span class="m-status">preflight</span></td></tr>`;
    }).join("");
    $("matrix").innerHTML = `
      <table class="matrix">
        <thead><tr><th>Field</th>${docs.map((doc) => `<th>${esc(docLabel(doc))}</th>`).join("")}<th>Status</th></tr></thead>
        <tbody>${rows}</tbody>
      </table>`;
  } else {
    $("matrix").innerHTML = '<div class="matrix-empty">Customer files stay in the browser. The built-in bundles above show the full 12-field matrix and exact source boxes.</div>';
  }
}

async function uploadFiles(fileList) {
  const files = Array.from(fileList || []);
  if (!files.length || state.running) return;
  const jsonFile = files.find((file) => file.name.toLowerCase().endsWith(".json") || file.type === "application/json");
  if (jsonFile) {
    try {
      const parsed = JSON.parse(await jsonFile.text());
      const bundle = isObject(parsed.bundle) ? parsed.bundle : parsed;
      const docs = Array.isArray(bundle.documents) ? bundle.documents : [];
      if (!docs.length) throw new Error("The JSON file has no documents array.");
      const counts = countFields(bundle);
      state.pilot = {
        kind: "json",
        bundle: { ...bundle, documents: docs },
        documentCount: docs.length,
        present: counts.present,
        missing: counts.missing,
        files: files.map((file) => file.name),
      };
      renderPilot();
      setStatus("JSON bundle checked locally · no upload, no server call.", `${docs.length} documents · ${counts.present} values present`, "ok");
      showToast("JSON preflight complete", "Use the pilot CTA for a full pixel-grounded audit.", "ok");
      return;
    } catch (error) {
      state.pilot = {
        kind: "files",
        files: files.map((file) => file.name),
        error: String(error.message),
      };
      renderPilot();
      setStatus("JSON could not be read locally.", String(error.message), "error");
      showToast("JSON preflight failed", String(error.message), "warn");
      return;
    }
  }
  state.pilot = { kind: "files", files: files.map((file) => file.name) };
  renderPilot();
  setStatus("Files received in static mode · no upload, no OCR.", `${files.length} file(s) · pilot handoff`, "ok");
  showToast("Static demo only", "Send up to five redacted shipments for a free full audit.", "warn");
}

/* ------------------------------------------------------------------ */
/* exports                                                             */
/* ------------------------------------------------------------------ */

function buildReportJson(audit) {
  return JSON.stringify(audit, null, 2);
}

function buildReportHtml(audit) {
  const bundle = audit.bundle || {};
  const summary = audit.summary;
  const docs = audit.documents || [];
  const sev = summary.by_severity;
  const colors = { CRITICAL: "#B32D24", HIGH: "#B4651F", WARNING: "#9A7A16" };
  const docIds = docs.map((doc) => doc.id);
  const docLabels = Object.fromEntries(docs.map((doc) => [doc.id, doc.label]));

  const cards = (audit.discrepancies || []).map((item) => {
    const rows = (item.doc_refs || []).map((ref) => {
      const box = ref.bbox ? ` [${ref.bbox.map((n) => Number(n).toFixed(3)).join(", ")}]` : "";
      return `<tr${ref.mismatch ? ' class="mismatch"' : ""}><td>${esc(ref.doc_label)}</td><td><code>${esc(ref.raw)}</code>${esc(box)}</td></tr>`;
    }).join("");
    return `
      <article class="finding">
        <div class="finding-head">
          <span class="pill" style="background:${colors[item.severity] || "#B32D24"}">${esc(item.severity)}</span>
          <h3>${esc(item.label)}</h3>
          <span class="kind">${esc(item.kind.replace(/_/g, " "))}</span>
        </div>
        <p class="detail">${esc(item.detail)}</p>
        <table class="mini"><thead><tr><th>Document</th><th>Value / normalized box</th></tr></thead><tbody>${rows}</tbody></table>
        <div class="grid2">
          <div><span class="micro">Estimated exposure</span><strong>${esc(money(item.estimated_risk_usd))}</strong></div>
          <div><span class="micro">Recommended action</span><span>${esc(item.recommended_action)}</span></div>
        </div>
        <p class="risk">${esc(item.risk_note)}</p>
      </article>`;
  }).join("");

  const matrixRows = (audit.field_matrix || []).map((row) => {
    const cells = docIds.map((docId) => {
      const value = (row.values || {})[docId] || {};
      if (value.raw == null) return '<td class="missing">missing</td>';
      return `<td class="${row.status === "match" ? "" : "flag"}"><code>${esc(value.raw)}</code></td>`;
    }).join("");
    return `<tr><td class="field">${esc(row.label)}</td>${cells}<td><span class="status ${esc(row.status)}">${esc(row.status)}</span></td></tr>`;
  }).join("");

  const bboxRows = [];
  (audit.discrepancies || []).forEach((item) => {
    (item.doc_refs || []).forEach((ref) => {
      if (!ref.bbox) return;
      bboxRows.push(`<tr><td>${esc(ref.doc_label)}</td><td>${esc(item.label)}</td><td><code>${esc(ref.raw)}</code></td><td><code>${ref.bbox.map((n) => Number(n).toFixed(4)).join(", ")}</code></td></tr>`);
    });
  });

  return `<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>FreightDoc Guard audit - ${esc(bundle.title || bundle.id || "audit")}</title>
<style>
  :root { --ink:#111416; --muted:#666a6b; --rule:#d9d6cf; --paper:#fbfaf7; --red:#B32D24; }
  * { box-sizing:border-box; }
  body { margin:0; background:#e9e7e1; color:var(--ink); font:14px/1.5 "Helvetica Neue",Arial,sans-serif; }
  .page { max-width:900px; margin:32px auto; background:var(--paper); padding:56px 64px; box-shadow:0 8px 40px rgba(0,0,0,.12); }
  header { display:flex; justify-content:space-between; gap:32px; border-bottom:2px solid var(--ink); padding-bottom:20px; }
  .brand { font-size:12px; letter-spacing:.16em; font-weight:700; }
  .brand span { color:var(--red); }
  h1 { font-size:30px; line-height:1.1; margin:6px 0 4px; letter-spacing:-.02em; }
  .meta { text-align:right; font-size:11px; color:var(--muted); line-height:1.7; }
  .summary { display:grid; grid-template-columns:repeat(4,1fr); gap:1px; background:var(--rule); border:1px solid var(--rule); margin:24px 0 32px; }
  .summary > div { background:var(--paper); padding:14px 16px; }
  .micro { display:block; font-size:9px; letter-spacing:.14em; text-transform:uppercase; color:var(--muted); }
  .big { font-size:22px; font-weight:600; }
  .verdict { font-weight:800; letter-spacing:.08em; color:${summary.verdict === "HOLD" ? "var(--red)" : "#333"}; }
  h2 { font-size:11px; letter-spacing:.16em; text-transform:uppercase; border-bottom:1px solid var(--rule); padding-bottom:8px; margin:36px 0 18px; }
  .finding { border:1px solid var(--rule); padding:18px 20px; margin-bottom:14px; background:#fff; page-break-inside:avoid; }
  .finding-head { display:flex; align-items:center; gap:10px; }
  .finding-head h3 { margin:0; font-size:16px; }
  .pill { color:#fff; font-size:9px; font-weight:700; letter-spacing:.1em; padding:3px 7px; }
  .kind { margin-left:auto; font-size:10px; color:var(--muted); text-transform:uppercase; letter-spacing:.1em; }
  .detail { font-size:12px; color:#333; }
  table { width:100%; border-collapse:collapse; font-size:11.5px; }
  th { text-align:left; font-size:9px; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); border-bottom:1px solid var(--rule); padding:5px 7px; }
  td { border-bottom:1px solid #efede7; padding:6px 7px; vertical-align:top; }
  tr.mismatch td { background:#fbefed; }
  code { font-family:"SFMono-Regular",Menlo,monospace; font-size:10.5px; }
  .grid2 { display:grid; grid-template-columns:160px 1fr; gap:16px; margin-top:10px; font-size:11px; }
  .risk { font-size:10.5px; color:var(--muted); border-left:2px solid var(--rule); padding-left:10px; }
  .status { font-size:9px; text-transform:uppercase; letter-spacing:.08em; }
  .status.match { color:#236b4c; } .status.mismatch { color:var(--red); } .status.missing { color:#8a6d1a; }
  td.flag { background:#fbefed; } td.missing { color:#8a6d1a; }
  td.field { font-weight:600; }
  .note { font-size:10.5px; color:var(--muted); margin-top:24px; border-top:1px solid var(--rule); padding-top:14px; }
  @media print { body { background:#fff; } .page { box-shadow:none; margin:0; max-width:none; } }
</style></head>
<body><main class="page">
  <header>
    <div>
      <div class="brand">FREIGHT<span>DOC</span> GUARD</div>
      <h1>3-Way Document Audit</h1>
      <div style="font-size:12px;color:#666">${esc(bundle.lane || "")}</div>
    </div>
    <div class="meta">
      Bundle <strong>${esc(bundle.id || "")}</strong><br>
      Shipment date ${esc(bundle.date || "")}<br>
      Generated ${esc(audit.generated_at || "")}<br>
      Engine ${esc(audit.engine && audit.engine.mode || "")} · ${esc(summary.engine_ms)} ms
    </div>
  </header>

  <section class="summary">
    <div><span class="micro">Verdict</span><span class="big verdict">${esc(summary.verdict)}</span></div>
    <div><span class="micro">Discrepancies</span><span class="big">${summary.discrepancies}</span>
      <span style="font-size:10px;color:#666">${sev.CRITICAL} critical · ${sev.HIGH} high · ${sev.WARNING} warning</span></div>
    <div><span class="micro">Estimated exposure</span><span class="big">${esc(money(summary.risk_exposure_usd))}</span></div>
    <div><span class="micro">Readiness score</span><span class="big">${summary.score}<span style="font-size:11px;color:#666"> / 100</span></span></div>
  </section>

  <h2>Findings · ${summary.discrepancies}</h2>
  ${cards || "<p>No cross-document discrepancies found. All compared fields align.</p>"}

  <h2>Field matrix · ${summary.fields_checked} fields checked</h2>
  <table><thead><tr><th>Field</th>${docIds.map((id) => `<th>${esc(docLabels[id])}</th>`).join("")}<th>Status</th></tr></thead><tbody>${matrixRows}</tbody></table>

  <h2>Grounding appendix · normalized boxes [x, y, w, h]</h2>
  <table><thead><tr><th>Document</th><th>Field</th><th>Value</th><th>Box</th></tr></thead><tbody>${bboxRows.join("")}</tbody></table>

  <p class="note">Deterministic local audit. Estimated exposure uses typical broker, storage and re-handling fees
  (critical $2,500; high $350; warning $75, adjusted for value/carton deltas). It is a planning estimate, not a quote.
  Sample documents are synthetic and contain fictional parties. This report is not legal or customs advice.</p>
</main></body></html>`;
}

function downloadBlob(data, type, filename) {
  const blob = new Blob([data], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
}

function downloadReport(format) {
  if (!state.audit || !state.bundle) return;
  const name = `freightdoc-audit-${String(state.bundle.id || "audit").replace(/[^A-Za-z0-9_-]/g, "-")}`;
  if (format === "json") {
    downloadBlob(buildReportJson(state.audit), "application/json;charset=utf-8", `${name}.json`);
  } else {
    downloadBlob(buildReportHtml(state.audit), "text/html;charset=utf-8", `${name}.html`);
  }
  showToast("Report exported", `The ${format.toUpperCase()} audit report is in your downloads.`, "ok");
}

/* ------------------------------------------------------------------ */
/* GPSR — client-side mirror of app/engine.py                          */
/* ------------------------------------------------------------------ */

function textValue(value) {
  if (value == null) return "";
  return String(value).replace(/\s+/g, " ").trim();
}

function dateOnly(value) {
  if (value instanceof Date && !Number.isNaN(value.getTime())) {
    return new Date(value.getFullYear(), value.getMonth(), value.getDate());
  }
  const raw = textValue(value);
  if (!raw) return null;
  let match = raw.match(/^(\d{4})-(\d{2})-(\d{2})$/);
  if (match) return new Date(Number(match[1]), Number(match[2]) - 1, Number(match[3]));
  match = raw.match(/^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$/);
  if (match) return new Date(Number(match[3]), Number(match[2]) - 1, Number(match[1]));
  match = raw.match(/^(\d{1,2})\s+([A-Za-z]+)\s+(\d{4})$/);
  if (match) {
    const months = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"];
    const monthName = match[2].toLowerCase();
    const monthIndex = months.findIndex((month) => month === monthName || month.slice(0, 3) === monthName);
    if (monthIndex >= 0) return new Date(Number(match[3]), monthIndex, Number(match[1]));
  }
  return null;
}

function isoDate(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function todayLocal() {
  const now = new Date();
  return new Date(now.getFullYear(), now.getMonth(), now.getDate());
}

function addDays(date, days) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);
}

function stringSetEqual(left, right) {
  const a = Array.from(new Set((left || []).map((item) => String(item)))).sort();
  const b = Array.from(new Set((right || []).map((item) => String(item)))).sort();
  return a.length === b.length && a.every((item, index) => item === b[index]);
}

function checkGpsrDossier(dossier, today = todayLocal()) {
  if (!isObject(dossier)) throw new Error("dossier must be a JSON object");
  const findings = [];
  const checklist = GPSR_CHECKLIST.map(([key, label]) => ({ key, label, status: "pass", note: "" }));
  const byKey = Object.fromEntries(checklist.map((item) => [item.key, item]));

  const add = (code, severity, title, detail, guidance, evidence = {}) => {
    findings.push({ id: code, code, severity, title, detail, guidance, evidence });
  };
  const fail = (key, status = "fail", note = "") => {
    byKey[key].status = status;
    byKey[key].note = note;
  };

  let rp = dossier.eu_responsible_person;
  if (typeof rp === "string") rp = { name: rp };
  rp = isObject(rp) ? rp : {};
  const rpName = textValue(rp.name);
  const rpAddress = textValue(rp.address);
  const rpEmail = textValue(rp.email);
  if (!(rpName || rpAddress || rpEmail)) {
    add(
      "GPSR-RP-MISSING",
      "CRITICAL",
      "No EU responsible person declared",
      "GPSR Art. 16 requires an economic operator established in the EU to act as responsible person before the product is placed on the EU market.",
      "Appoint an EU importer, authorised representative or fulfilment provider and publish their name, postal address and email on the product and listing."
    );
    fail("eu_responsible_person", "fail", "Not declared");
  } else if (!(rpName && rpAddress && rpEmail)) {
    const missing = [["name", rpName], ["postal address", rpAddress], ["email", rpEmail]]
      .filter(([, value]) => !value).map(([label]) => label);
    add(
      "GPSR-RP-INCOMPLETE",
      "HIGH",
      "EU responsible person is incomplete",
      "The responsible person record is missing: " + missing.join(", ") + ".",
      "Complete the name, EU postal address and a reachable email for the responsible person.",
      { missing }
    );
    fail("eu_responsible_person", "warn", "Missing " + missing.join(", "));
  }

  const ceMarking = dossier.ce_marking;
  const docOfConformity = dossier.declaration_of_conformity;
  if (ceMarking !== true) {
    add(
      "GPSR-CE-MISSING",
      "CRITICAL",
      "CE marking not evidenced",
      "The dossier does not confirm CE marking for a product placed on the EU market.",
      "Attach the EU declaration of conformity and a product/label photo showing the CE mark, notified body number if applicable.",
      { ce_marking: ceMarking }
    );
    fail("ce_marking", "fail", "Not evidenced");
  }
  if (docOfConformity !== true) {
    add(
      "GPSR-DOC-MISSING",
      "HIGH",
      "EU declaration of conformity missing",
      "A signed EU declaration of conformity must be available for the product and retained for 10 years.",
      "Prepare a DoC referencing the applicable harmonised standards, model and batch, signed by the manufacturer.",
      { declaration_of_conformity: docOfConformity }
    );
    fail("ce_marking", "warn", "CE mark shown, DoC missing");
  }

  const report = isObject(dossier.test_report) ? dossier.test_report : {};
  const hasReport = Object.keys(report).length > 0;
  const issued = dateOnly(report.issued);
  const validUntil = dateOnly(report.valid_until);
  if (!hasReport) {
    add(
      "GPSR-TEST-MISSING",
      "HIGH",
      "No test report attached",
      "The dossier does not include a safety/compliance test report supporting the CE claim.",
      "Attach the latest EN/IEC test report for the product and power system, including the lab accreditation."
    );
    fail("test_report", "fail", "Not provided");
  } else if (validUntil === null) {
    add(
      "GPSR-TEST-UNDATED",
      "WARNING",
      "Test report has no validity date",
      "A test report is present but its validity/next-review date could not be established.",
      "Record the report issue date, standard revision and next review date in the dossier.",
      { standard: report.standard, issued: report.issued }
    );
    fail("test_report", "warn", "Validity date missing");
  } else if (validUntil.getTime() < today.getTime()) {
    add(
      "GPSR-TEST-EXPIRED",
      "HIGH",
      "Test report has expired",
      `Test report expired on ${isoDate(validUntil)} (today ${isoDate(today)}); it cannot demonstrate current conformity.`,
      "Commission retesting against the current standard revision and update the DoC before shipping.",
      { standard: report.standard, valid_until: isoDate(validUntil) }
    );
    fail("test_report", "fail", `Expired ${isoDate(validUntil)}`);
  } else if (validUntil.getTime() <= addDays(today, 90).getTime()) {
    add(
      "GPSR-TEST-EXPIRING",
      "WARNING",
      "Test report expires within 90 days",
      `Test report validity ends ${isoDate(validUntil)}; plan retesting before the next shipment.`,
      "Schedule retesting now and keep the new report in the technical file.",
      { valid_until: isoDate(validUntil) }
    );
    fail("test_report", "warn", `Expires ${isoDate(validUntil)}`);
  }
  if (issued === null && hasReport) {
    add(
      "GPSR-TEST-ISSUE-DATE",
      "WARNING",
      "Test report issue date missing",
      "The report issue date is required to prove the test predates the shipment and matches the current design.",
      "Add the issue date and report number to the dossier index."
    );
  }

  const batchCodes = Array.isArray(dossier.batch_codes) ? dossier.batch_codes : [];
  const docsCodes = Array.isArray(dossier.batch_codes_on_docs) ? dossier.batch_codes_on_docs : [];
  if (!batchCodes.length) {
    add(
      "GPSR-BATCH-MISSING",
      "HIGH",
      "No batch or lot code recorded",
      "The product cannot be traced to a production batch, which blocks recalls and market-surveillance requests.",
      "Assign a lot code and print it on the product, packaging and shipping documents."
    );
    fail("batch_traceability", "fail", "No batch code");
  } else if (docsCodes.length && !stringSetEqual(batchCodes, docsCodes)) {
    add(
      "GPSR-BATCH-MISMATCH",
      "HIGH",
      "Batch codes differ between dossier and documents",
      `Dossier batch ${batchCodes.join(", ")} vs documents ${docsCodes.join(", ")}.`,
      "Reconcile the lot code across the label, invoice, packing list and technical file before shipment.",
      { dossier: batchCodes, documents: docsCodes }
    );
    fail("batch_traceability", "fail", "Codes mismatch");
  }
  if (dossier.traceability_contact !== true) {
    add(
      "GPSR-TRACEABILITY-CONTACT",
      "WARNING",
      "Traceability contact not confirmed",
      "A contact route for recall and consumer enquiries is not recorded in the dossier.",
      "Add a monitored EU contact (email/phone) to the label and technical file.",
      { traceability_contact: dossier.traceability_contact }
    );
    if (byKey.batch_traceability.status === "pass") fail("batch_traceability", "warn", "Contact route missing");
  }

  const warnings = isObject(dossier.safety_warnings) ? dossier.safety_warnings : {};
  if (warnings.present !== true) {
    add(
      "GPSR-WARNINGS-MISSING",
      "CRITICAL",
      "Safety warnings and instructions missing",
      "GPSR requires safety information and instructions in the language(s) of the member states where the product is sold.",
      "Attach the full instruction manual, warning pictograms and power-pack handling instructions.",
      { present: warnings.present }
    );
    fail("safety_warnings", "fail", "Not provided");
  } else {
    if (warnings.has_electric_shock_warning === false) {
      add(
        "GPSR-WARNINGS-SHOCK",
        "HIGH",
        "Electrical shock warning missing",
        "The safety sheet does not include an electrical-shock warning for this powered product.",
        "Add the recognised electric-shock pictogram and text to the product label and manual."
      );
      fail("safety_warnings", "warn", "Shock warning missing");
    }
    if (warnings.has_battery_transport_warning === false) {
      add(
        "GPSR-WARNINGS-BATTERY",
        "HIGH",
        "Battery transport warning missing",
        "The dossier lacks a lithium-battery transport/handling warning (UN3480/UN3481 relevant).",
        "Add battery handling, state-of-charge and transport warnings to the manual and packaging."
      );
      fail("safety_warnings", "warn", "Battery warning missing");
    }
  }

  const languages = (Array.isArray(warnings.languages) ? warnings.languages : []).map((item) => String(item).toUpperCase());
  if (warnings.present === true) {
    if (languages.length < 5 || !languages.includes("EN")) {
      add(
        "GPSR-WARNINGS-LANGUAGES",
        "WARNING",
        "Limited language coverage for safety information",
        `Warnings are provided in ${languages.length} language(s): ${languages.join(", ") || "none"}.`,
        "Confirm the countries of sale and provide warnings in every required official language; keep EN as the master.",
        { languages }
      );
      fail("language_coverage", "warn", `${languages.length} language(s)`);
    }
  }

  const importer = textValue(dossier.importer);
  if (!importer) {
    add(
      "GPSR-IMPORTER-MISSING",
      "WARNING",
      "Importer identity not recorded",
      "The EU importer placing the product on the market is not identified in the dossier.",
      "Record the importer legal name and EU address; this can be the responsible person."
    );
    fail("importer", "warn", "Not recorded");
  }

  const documents = Array.isArray(dossier.documents) ? dossier.documents : [];
  if (!documents.length) {
    add(
      "GPSR-EVIDENCE-MISSING",
      "WARNING",
      "Supporting evidence pack is empty",
      "No document index was supplied with the dossier.",
      "Attach the DoC, test reports, label artwork, IFU and batch records to a versioned evidence pack."
    );
    fail("evidence_pack", "warn", "No documents listed");
  }

  const bySeverity = { CRITICAL: 0, HIGH: 0, WARNING: 0 };
  findings.forEach((finding) => { bySeverity[finding.severity] += 1; });
  const score = Math.max(0, 100 - 32 * bySeverity.CRITICAL - 14 * bySeverity.HIGH - 5 * bySeverity.WARNING);
  const status = bySeverity.CRITICAL ? "NOT_READY" : (findings.length ? "CONDITIONAL" : "READY");
  findings.sort((left, right) => {
    const severityDiff = SEVERITY_ORDER[right.severity] - SEVERITY_ORDER[left.severity];
    return severityDiff || left.code.localeCompare(right.code);
  });
  const passed = checklist.filter((item) => item.status === "pass").length;
  return {
    product_name: dossier.product_name || dossier.product || "Unnamed product",
    model: dossier.model,
    checked_at: new Date().toISOString(),
    assessment_date: isoDate(today),
    status,
    score,
    summary: {
      total: findings.length,
      by_severity: bySeverity,
      checks_passed: passed,
      checks_total: GPSR_CHECKLIST.length,
    },
    findings,
    checklist,
    disclaimer: "Pre-check only; not legal advice. GPSR obligations depend on product category and markets of sale.",
  };
}

function fillGpsrForm(dossier) {
  $("gpsrProduct").value = dossier.product_name || "";
  $("gpsrModel").value = dossier.model || "";
  $("gpsrManufacturer").value = dossier.manufacturer || "";
  $("gpsrImporter").value = dossier.importer || "";
  const rp = dossier.eu_responsible_person || {};
  $("gpsrRpName").value = rp.name || "";
  $("gpsrRpAddress").value = rp.address || "";
  $("gpsrRpEmail").value = rp.email || "";
  $("gpsrCe").checked = dossier.ce_marking === true;
  $("gpsrDoc").checked = dossier.declaration_of_conformity === true;
  const report = dossier.test_report || {};
  $("gpsrStandard").value = report.standard || "";
  $("gpsrIssued").value = report.issued || "";
  $("gpsrValid").value = report.valid_until || "";
  $("gpsrBatch").value = (dossier.batch_codes || []).join(", ");
  $("gpsrBatchDocs").value = (dossier.batch_codes_on_docs || []).join(", ");
  $("gpsrTrace").checked = dossier.traceability_contact === true;
  const warnings = dossier.safety_warnings || {};
  $("gpsrWarnings").checked = warnings.present === true;
  $("gpsrShock").checked = warnings.has_electric_shock_warning === true;
  $("gpsrBattery").checked = warnings.has_battery_transport_warning === true;
  const languages = (warnings.languages || []).map((item) => String(item).toUpperCase());
  document.querySelectorAll('input[name="gpsrLang"]').forEach((input) => {
    input.checked = languages.includes(input.value);
  });
  $("gpsrDocuments").value = (dossier.documents || []).join("\n");
}

function gpsrDossierFromForm() {
  const split = (value) => value.split(",").map((item) => item.trim()).filter(Boolean);
  return {
    product_name: $("gpsrProduct").value.trim(),
    model: $("gpsrModel").value.trim(),
    manufacturer: $("gpsrManufacturer").value.trim(),
    importer: $("gpsrImporter").value.trim(),
    eu_responsible_person: {
      name: $("gpsrRpName").value.trim(),
      address: $("gpsrRpAddress").value.trim(),
      email: $("gpsrRpEmail").value.trim(),
    },
    ce_marking: $("gpsrCe").checked,
    declaration_of_conformity: $("gpsrDoc").checked,
    test_report: {
      standard: $("gpsrStandard").value.trim(),
      issued: $("gpsrIssued").value,
      valid_until: $("gpsrValid").value,
    },
    batch_codes: split($("gpsrBatch").value),
    batch_codes_on_docs: split($("gpsrBatchDocs").value),
    traceability_contact: $("gpsrTrace").checked,
    safety_warnings: {
      present: $("gpsrWarnings").checked,
      languages: Array.from(document.querySelectorAll('input[name="gpsrLang"]:checked')).map((input) => input.value),
      has_electric_shock_warning: $("gpsrShock").checked,
      has_battery_transport_warning: $("gpsrBattery").checked,
    },
    documents: $("gpsrDocuments").value.split("\n").map((line) => line.trim()).filter(Boolean),
  };
}

function runGpsr() {
  const button = $("gpsrRun");
  button.disabled = true;
  button.textContent = "Checking dossier…";
  try {
    const result = checkGpsrDossier(gpsrDossierFromForm());
    state.gpsrResult = result;
    renderGpsr(result);
  } catch (error) {
    $("gpsrResults").innerHTML = `<div class="results-empty"><p>${esc(error.message)}</p></div>`;
  } finally {
    button.disabled = false;
    button.textContent = "Run GPSR pre-check";
  }
}

function renderGpsr(result) {
  const classFor = result.status === "READY" ? "ready" : (result.status === "CONDITIONAL" ? "conditional" : "");
  const label = result.status === "READY" ? "READY" : (result.status === "CONDITIONAL" ? "CONDITIONAL" : "NOT MARKET-READY");
  const sev = result.summary.by_severity;
  const checklist = result.checklist.map((item) => `
    <div class="gpsr-check ${item.status}">
      <span>${esc(item.label)}</span>
      <span class="g-note">${esc(item.note || item.status)}</span>
    </div>`).join("");
  const findings = result.findings.map((item) => `
    <article class="gpsr-finding ${item.severity.toLowerCase()}">
      <div class="gf-head">
        <span class="sev-chip ${item.severity.toLowerCase()}">${esc(item.severity)}</span>
        <h4>${esc(item.title)}</h4>
        <span class="gf-code">${esc(item.code)}</span>
      </div>
      <p>${esc(item.detail)}</p>
      <p class="gf-guide">→ ${esc(item.guidance)}</p>
    </article>`).join("");
  $("gpsrResults").innerHTML = `
    <div class="gpsr-summary">
      <div class="gpsr-status">
        <div>
          <span class="micro">${esc(result.product_name)}${result.model ? " · " + esc(result.model) : ""}</span>
          <div style="margin-top:9px"><span class="readiness-stamp ${classFor}">${esc(label)}</span></div>
        </div>
        <div class="gpsr-score"><span>READINESS</span><strong>${result.score}<small>/100</small></strong></div>
      </div>
      <div class="readiness-bar"><i class="${classFor}" style="width:${result.score}%"></i></div>
      <div class="gpsr-counts">
        <span><b>${sev.CRITICAL}</b> critical</span>
        <span><b>${sev.HIGH}</b> high</span>
        <span><b>${sev.WARNING}</b> warning</span>
        <span><b>${result.summary.checks_passed}/${result.summary.checks_total}</b> checks passed</span>
      </div>
    </div>
    <div class="gpsr-checklist">${checklist}</div>
    <div class="gpsr-findings">${findings || '<div class="gpsr-check">No gaps found in this dossier.</div>'}</div>
    <p class="results-foot">${esc(result.disclaimer)} Assessment date ${esc(result.assessment_date)}.</p>`;
}

function loadGpsrSample({ run = false } = {}) {
  try {
    if (!state.gpsrSample) throw new Error("Sample dossier is unavailable.");
    fillGpsrForm(state.gpsrSample);
    if (run) runGpsr();
  } catch (error) {
    $("gpsrResults").innerHTML = `<div class="results-empty"><span class="micro">SAMPLE UNAVAILABLE</span><p>${esc(error.message)}</p></div>`;
  }
}

/* ------------------------------------------------------------------ */
/* events                                                              */
/* ------------------------------------------------------------------ */

function bindEvents() {
  $("runAudit").addEventListener("click", runAudit);
  $("uploadInput").addEventListener("change", (event) => {
    uploadFiles(event.target.files);
    event.target.value = "";
  });
  $("exportHtml").addEventListener("click", () => downloadReport("html"));
  $("exportJson").addEventListener("click", () => downloadReport("json"));
  bindViewerEvents();

  const dropZone = $("dropZone");
  let dragDepth = 0;
  ["dragenter", "dragover"].forEach((type) => {
    dropZone.addEventListener(type, (event) => {
      event.preventDefault();
      dragDepth += 1;
      dropZone.classList.add("dragover");
    });
  });
  ["dragleave", "drop"].forEach((type) => {
    dropZone.addEventListener(type, (event) => {
      event.preventDefault();
      dragDepth = Math.max(0, dragDepth - 1);
      if (!dragDepth) dropZone.classList.remove("dragover");
      if (type === "drop" && event.dataTransfer && event.dataTransfer.files.length) {
        uploadFiles(event.dataTransfer.files);
      }
    });
  });

  $("gpsrForm").addEventListener("submit", (event) => {
    event.preventDefault();
    runGpsr();
  });
  $("gpsrSample").addEventListener("click", (event) => {
    event.preventDefault();
    loadGpsrSample({ run: true });
  });
}

document.addEventListener("DOMContentLoaded", init);

window.FreightDocDemo = {
  get state() { return state; },
  isReady: () => Boolean(state.ready && state.samplesReady && state.audit),
  reportJson: () => buildReportJson(state.audit),
  reportHtml: () => buildReportHtml(state.audit),
  upload: uploadFiles,
  runGpsr,
  gpsr: () => state.gpsrResult,
};
