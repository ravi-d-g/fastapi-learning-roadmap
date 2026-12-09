"use strict";
const $ = (selector, root = document) => root.querySelector(selector);
const content = $("#content");
let catalog, screenToken = 0, toastTimer;
const STORAGE = "python-workshop-day02-v1";
const freshProgress = () => ({ runs: {}, attempted: {}, references: {}, independent: {}, api: {}, topicAssessments: {}, assessment: null });
let progress = freshProgress(), theme = "dark";
try {
  const stored = JSON.parse(localStorage.getItem(STORAGE) || "null");
  if (stored?.progress) {
    for (const key of ["runs", "attempted", "references", "independent", "api", "topicAssessments"]) {
      const value = stored.progress[key];
      if (value && typeof value === "object" && !Array.isArray(value)) progress[key] = value;
    }
    const score = stored.progress.assessment;
    if (score && Array.isArray(score.results) && score.topics && typeof score.percent === "number") progress.assessment = score;
    if (["dark", "light"].includes(stored.theme)) theme = stored.theme;
  }
} catch (_) { /* Corrupt or unavailable storage starts a fresh session. */ }
function node(tag, attrs = {}, ...children) {
  const element = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (key.startsWith("on")) element.addEventListener(key.slice(2), value);
    else if (key === "class") element.className = value;
    else if (key === "checked") element.checked = value;
    else if (key === "value") element.value = value;
    else element.setAttribute(key, String(value));
  }
  for (const child of children.flat(Infinity)) {
    if (child !== null && child !== undefined) element.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return element;
}
const json = value => JSON.stringify(value, null, 2);
const pretty = value => node("pre", { class: "code output" }, json(value));
const button = (text, handler, kind = "") => node("button", { type: "button", class: kind, onclick: handler }, text);
const panel = (...children) => node("section", { class: "panel" }, ...children);
function toast(message) {
  clearTimeout(toastTimer); $("#toast").textContent = message; $("#toast").style.display = "block";
  toastTimer = setTimeout(() => { $("#toast").style.display = "none"; }, 3500);
}
function save() {
  try { localStorage.setItem(STORAGE, json({ version: 1, theme, progress })); }
  catch (_) { toast("Storage unavailable. Progress lasts only for this session."); }
}
function applyTheme() {
  document.documentElement.dataset.theme = theme;
  $("#theme-toggle").textContent = theme === "dark" ? "Light theme" : "Dark theme";
}
$("#theme-toggle").addEventListener("click", () => { theme = theme === "dark" ? "light" : "dark"; applyTheme(); save(); });
applyTheme();
async function copy(text) {
  try { await navigator.clipboard.writeText(text); toast("Copied to clipboard."); }
  catch (_) { toast("Clipboard unavailable. Select and copy the displayed text."); }
}
async function request(url, options = {}) {
  const controller = new AbortController(), timer = setTimeout(() => controller.abort(), 15000);
  try {
    const response = await fetch(url, { ...options, signal: controller.signal });
    const data = await response.json();
    if (!response.ok) throw new Error(`HTTP ${response.status}: ${json(data.detail ?? data)}`);
    return data;
  } finally { clearTimeout(timer); }
}
const post = (url, body) => request(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
function heading(eyebrow, title, description, badge = "LOCAL WORKBENCH") {
  return node("div", { class: "page-heading" }, node("div", {}, node("div", { class: "eyebrow" }, eyebrow), node("h1", {}, title), node("p", {}, description)), node("span", { class: "badge success" }, badge));
}
function metric(label, value, detail) {
  return node("div", { class: "metric" }, node("span", { class: "label" }, label), node("span", { class: "value" }, value), node("small", {}, detail));
}
function setStatus(element, message, state = "") { element.className = `status ${state}`; element.textContent = message; }
const progressCount = key => Object.values(progress[key]).filter(Boolean).length;
const operationCount = topic => topic === "challenge" ? 15 : Object.keys(catalog.operations[topic]).length;
function topicCoverage(topic) {
  return topic === "challenge" ? progressCount("references") : Object.keys(catalog.operations[topic]).filter(op => progress.runs[`${topic}:${op}`]).length;
}
function overview() {
  content.append(heading("YOUR NEXT STEP / DAY 02", "Build fluency. One concept at a time.", "Explore Python collections and control flow, inspect real execution, then apply what you learn to an industrial asset API."));
  const assessed = progress.assessment;
  content.append(node("div", { class: "metrics" },
    metric("Topics", "10", `${catalog.topics.filter(t => topicCoverage(t.id) > 0).length} explored so far`),
    metric("Reference challenges", `${progressCount("references")} / 15`, `${progressCount("attempted")} challenges attempted`),
    metric("Independent practice", `${progressCount("independent")} / 15`, "Self-reported, never inferred"),
    metric("Knowledge check", assessed ? `${assessed.percent}%` : "Not taken", "30 questions · 10 topics")));
  content.append(node("div", { class: "section-title" }, node("h2", {}, "Your learning workbench"), node("span", { class: "badge" }, "10 TOPICS")));
  const cards = node("div", { class: "topic-grid" });
  catalog.topics.forEach((topic, index) => {
    const completed = topicCoverage(topic.id), total = operationCount(topic.id);
    const score = progress.topicAssessments[String(index + 1)] || assessed?.topics?.[String(index + 1)];
    cards.append(node("a", { class: "topic-card", href: `#${topic.id}` },
      node("span", { class: "topic-number" }, String(index + 1).padStart(2, "0")),
      node("div", {}, node("h3", {}, topic.title), node("p", {}, topic.description),
        node("small", {}, `${completed} / ${total} references explored${score ? ` · assessment ${score.correct}/${score.total}` : ""}`),
        node("div", { class: "progress-track" }, node("span", { style: `width:${Math.min(100, completed / total * 100)}%` }))), node("span", { class: "muted" }, "↗")));
  });
  content.append(cards, node("div", { class: "notice" }, "Reference execution shows how Python works; it does not prove that you solved the exercise. Independent practice is a separate self-report. Assessment scores are graded by the backend."));
  const weak = assessed?.weak_topics?.map(id => catalog.topics[Number(id) - 1]?.title).filter(Boolean) || [];
  const readiness = assessed && assessed.percent >= 80 && progressCount("independent") === 15 ? "Ready for a mentor review" : "Practice in progress";
  content.append(panel(node("h2", {}, "Revision & readiness"), node("p", {}, readiness),
    node("p", { class: "muted" }, weak.length ? `Revise: ${weak.join(", ")}.` : assessed ? "No weak concepts in the latest assessment. Re-solve the challenges unaided." : "Take the knowledge check to identify weak concepts. Start with copies, loop-else and iterator consumption."),
    node("p", { class: "muted" }, `API verification: ${progressCount("api")} / 17 endpoints returned successful responses through the Explorer. This records successful requests, not exhaustive testing.`),
    node("div", { class: "toolbar" }, button("Export progress JSON", () => {
      const url = URL.createObjectURL(new Blob([json({ version: 1, exported_at: new Date().toISOString(), progress })], { type: "application/json" }));
      node("a", { href: url, download: "day02-learning-progress.json" }).click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
    }), button("Reset learning progress", () => {
      if (confirm("Reset all local reference runs, self-reported practice and assessment results? This cannot be undone.")) { progress = freshProgress(); save(); render(); }
    }))));
}
const choices = { action: ["break", "continue", "pass"], transform: ["square", "double", "negate"], filter: ["all", "even", "odd", "positive"], role: ["viewer", "operator", "admin"], sort_by: ["id", "name", "temperature", "pressure"], sort_order: ["asc", "desc"] };
function inputFields(data, topic, operation) {
  const container = node("div", { class: "controls" }), getters = {};
  for (const [key, value] of Object.entries(data)) {
    let input, read;
    if (typeof value === "boolean") {
      input = node("input", { type: "checkbox", checked: value, "data-field": key }); read = () => input.checked;
    } else if (Array.isArray(value) || value !== null && typeof value === "object") {
      input = node("textarea", { rows: 3, "data-field": key, spellcheck: "false" }, json(value));
      read = () => { try { return JSON.parse(input.value); } catch (_) { throw new Error(`${key}: enter valid JSON.`); } };
    } else if (choices[key] && typeof value === "string") {
      input = node("select", { "data-field": key }, choices[key].map(choice => node("option", { value: choice }, choice))); input.value = value; read = () => input.value;
    } else if (typeof value === "number") {
      const slider = topic === "conditions" && operation === "health" && ["temperature", "pressure"].includes(key);
      input = node("input", { type: slider ? "range" : "number", value, step: "any", "data-field": key });
      if (slider) { input.min = "0"; input.max = key === "pressure" ? "250" : "150"; input.step = "0.5"; }
      read = () => { if (!input.value.trim()) throw new Error(`${key}: a number is required.`); const n = Number(input.value); if (!Number.isFinite(n)) throw new Error(`${key}: enter a finite number.`); return n; };
    } else { input = node("input", { type: "text", value: value ?? "", "data-field": key }); read = () => input.value; }
    getters[key] = read;
    const label = node("label", { class: Array.isArray(value) || typeof value === "object" && value !== null ? "wide" : "" }, key.replaceAll("_", " "));
    if (input.type === "range") {
      const display = node("span", {}, ` · ${value}`); label.append(display); input.addEventListener("input", () => { display.textContent = ` · ${input.value}`; });
    }
    label.append(input); container.append(label);
  }
  return { container, read: () => Object.fromEntries(Object.entries(getters).map(([key, getter]) => [key, getter()])) };
}
function showExecution(target, result) {
  target.replaceChildren(node("div", { class: "output-meta" }, node("span", { class: `badge ${result.status === "success" ? "success" : ""}` }, result.status.toUpperCase()), node("span", {}, `${result.duration_ms} ms · Python backend`)));
  if (result.status === "error") { target.append(node("div", { class: "status error", role: "alert" }, result.validation_errors.join("\n"))); return; }
  target.append(node("div", { class: "panel-label" }, "ACTUAL PYTHON OUTPUT"), pretty(result.output));
  target.append(node("div", { class: `status ${result.passed === false ? "error" : result.passed === true ? "success" : ""}` }, `${result.passed === true ? "PASS · " : result.passed === false ? "FAIL · " : ""}${result.comparison}`));
  if (result.passed !== null) target.append(node("div", { class: "panel-label" }, "EXPECTED OUTPUT"), pretty(result.expected));
  if (result.before !== null) target.append(node("details", {}, node("summary", {}, "Before / after state"), node("div", { class: "split" }, pretty(result.before), pretty(result.after))));
  if (result.output?.regions) {
    const r = result.output.regions;
    target.append(node("div", { class: "venn", "aria-label": "Venn diagram of Python set results" },
      node("div", { class: "venn-circle" }, "A only", node("p", {}, json(r.only_a))),
      node("div", { class: "venn-middle" }, "A ∩ B", node("p", {}, json(r.both))),
      node("div", { class: "venn-circle" }, "B only", node("p", {}, json(r.only_b)))));
  }
  if (result.steps.length) {
    let index = 0;
    const text = node("pre", { class: "code output" }), caption = node("span", { class: "muted" });
    const slider = node("input", { type: "range", min: 0, max: result.steps.length - 1, value: 0, step: 1, "aria-label": "Execution step" });
    const update = () => { text.textContent = json(result.steps[index]); caption.textContent = `Step ${index + 1} of ${result.steps.length}`; slider.value = index; };
    slider.addEventListener("input", () => { index = Number(slider.value); update(); }); update();
    target.append(node("div", { class: "steps" }, node("div", { class: "panel-label" }, "EXECUTION TRACE"), slider, text, node("div", { class: "toolbar" },
      button("Previous", () => { index = Math.max(0, index - 1); update(); }), button("Next step", () => { index = Math.min(result.steps.length - 1, index + 1); update(); }), caption)));
  }
}
function workbench(topic, challenge = false) {
  const info = catalog.topics.find(item => item.id === topic), index = catalog.topics.indexOf(info) + 1;
  content.append(heading(`TOPIC ${String(index).padStart(2, "0")} / EXPERIMENT`, info.title, info.description, "EXECUTES REAL PYTHON"));
  const selector = node("select", { id: "operation-select", "aria-label": challenge ? "Challenge" : "Operation" });
  if (challenge) catalog.challenges.forEach(item => selector.append(node("option", { value: item.id }, `${String(item.id).padStart(2, "0")} · ${item.title}`)));
  else Object.keys(catalog.operations[topic]).forEach(op => selector.append(node("option", { value: op }, op.replaceAll("_", " "))));
  const body = node("div", {}); content.append(panel(node("label", {}, challenge ? "Choose a coding challenge" : "Choose an operation", selector)), body);
  let activeRun = 0;
  function draw() {
    activeRun++;
    const current = challenge ? catalog.challenges.find(item => item.id === Number(selector.value)) : null;
    const operation = current ? current.operation : selector.value;
    const spec = current ? { data: current.cases[0].data, code: "# Try this independently before revealing the reference.", description: current.problem } : catalog.operations[topic][operation];
    body.replaceChildren();
    const caseSelect = current ? node("select", { "aria-label": "Test case" }, current.cases.map((_, i) => node("option", { value: i }, `Case ${i + 1}${i > 0 ? " · edge / alternative" : " · sample"}`))) : null;
    const inputPanel = panel(node("h2", {}, "01 / Input"), node("p", { class: "muted" }, spec.description || "Edit the parameters, predict the result, then run the Python reference."));
    let fields, defaults = structuredClone(spec.data);
    const fieldHost = node("div", {}), expectedPreview = node("pre", { class: "code output" });
    const prediction = node("textarea", { rows: 2, placeholder: "Optional JSON prediction, e.g. [0, 2, 4]", "aria-label": "Expected output prediction" });
    const output = node("div", { id: "execution-output" }, node("div", { class: "empty" }, "Your output appears here. Every run executes Python on the backend."));
    function resetFields() { fields = inputFields(defaults, topic, operation); fieldHost.replaceChildren(fields.container); }
    resetFields();
    if (current) {
      inputPanel.append(node("span", { class: "badge" }, current.difficulty), node("label", {}, "Predefined test case", caseSelect));
      expectedPreview.textContent = json(current.cases[0].expected);
      caseSelect.addEventListener("change", () => { activeRun++; defaults = structuredClone(current.cases[Number(caseSelect.value)].data); resetFields(); expectedPreview.textContent = json(current.cases[Number(caseSelect.value)].expected); runButton.disabled = false; output.replaceChildren(node("div", { class: "empty" }, "Run this case to see actual Python output.")); });
    }
    inputPanel.append(fieldHost);
    if (current) inputPanel.append(node("div", { class: "panel-label" }, "FIXTURE EXPECTATION · ONLY FOR UNEDITED INPUT"), expectedPreview);
    else inputPanel.append(node("label", {}, "Predict the output (optional JSON)", prediction));
    const runStatus = node("div", { class: "status", role: "status" }), code = node("pre", { class: "code", id: "python-code" }, spec.code);
    const run = async () => {
      const version = ++activeRun; runButton.disabled = true; setStatus(runStatus, "Running Python…");
      try {
        const payload = { operation, data: fields.read() };
        if (current) { payload.case_id = Number(caseSelect.value); progress.attempted[current.id] = true; save(); }
        else if (prediction.value.trim()) { try { payload.prediction = JSON.parse(prediction.value); } catch (_) { throw new Error("Prediction must be valid JSON."); } payload.has_prediction = true; }
        const result = await post(`/api/playground/${current ? `challenge/${current.id}` : topic}`, payload);
        if (version !== activeRun || !output.isConnected) return;
        showExecution(output, result); setStatus(runStatus, result.status === "success" ? "Python execution completed." : result.validation_errors.join("; "), result.status);
        if (result.status === "success") {
          if (current && result.passed === true && result.comparison === "Compared with predefined fixture") progress.references[current.id] = true;
          else if (!current) progress.runs[`${topic}:${operation}`] = true;
          save();
        }
      } catch (error) { if (version === activeRun) { setStatus(runStatus, error.message, "error"); output.replaceChildren(node("div", { class: "status error" }, error.message)); } }
      finally { if (version === activeRun) runButton.disabled = false; }
    };
    const runButton = button(current ? "Run test case" : "Run Python →", run, "primary");
    inputPanel.append(node("div", { class: "toolbar" }, runButton, button("Reset", () => { activeRun++; resetFields(); prediction.value = ""; runButton.disabled = false; output.replaceChildren(node("div", { class: "empty" }, "Inputs reset. Run Python to see a new result.")); setStatus(runStatus, "Reset to the selected sample."); })), runStatus);
    const codePanel = panel(node("div", { class: "panel-header" }, node("h2", {}, "Python reference"), button("Copy Code", () => copy(code.textContent))), code);
    if (current) {
      const reveal = button("Reveal solution", async () => {
        try { code.textContent = (await request(`/api/playground/challenge/${current.id}/solution`)).code; reveal.textContent = "Solution revealed"; }
        catch (error) { toast(error.message); }
      }); codePanel.prepend(reveal);
      const independent = node("input", { type: "checkbox", checked: Boolean(progress.independent[current.id]), id: "independent-check" });
      independent.addEventListener("change", () => { progress.independent[current.id] = independent.checked; save(); toast("Independent practice self-report updated."); });
      inputPanel.append(node("div", { class: "check-row" }, independent, node("label", { for: "independent-check" }, "I solved this independently before revealing the reference.")));
    }
    body.append(node("div", { class: "split" }, node("div", {}, inputPanel, codePanel), panel(node("h2", {}, "02 / Output & execution"), output)));
    if (topic === "conditions" && operation === "health") {
      let timer; fieldHost.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => { if (fieldHost.isConnected) run(); }, 250); });
    }
    body.append(node("div", { class: "notice" }, "Limits: 100 items per collection, 100 loop iterations, factorial ≤100. Operations are predefined; no arbitrary code is accepted. ", node("a", { href: `#assessment?topic=${index}` }, "Take topic assessment →")));
  }
  selector.addEventListener("change", draw); draw();
}

async function assessment(topicFilter) {
  const token = screenToken;
  if (topicFilter && !/^(10|[1-9])$/.test(topicFilter)) topicFilter = null;
  content.append(heading("VERIFY YOUR UNDERSTANDING", topicFilter ? `Topic ${topicFilter} knowledge check` : "The Day 2 knowledge check", "Thirty questions across ten topics. Unanswered questions count as incorrect. Retakes replace the latest result; reference runs never affect your score."));
  const host = panel(node("p", { class: "loading" }, "Loading questions…")); content.append(host);
  try {
    const questions = await request("/api/playground/assessment"); if (token !== screenToken) return;
    const selected = topicFilter ? questions.filter(q => q.topic === Number(topicFilter)) : questions;
    host.replaceChildren();
    const form = node("form", {}), status = node("div", { class: "status", role: "status" }), resultHost = node("div", {});
    selected.forEach(q => {
      const block = node("section", { class: "question", "data-question": q.id }, node("span", { class: "badge" }, `TOPIC ${q.topic}`), node("h3", {}, `${q.id}. ${q.question}`));
      q.options.forEach((option, i) => block.append(node("label", {}, node("input", { type: "radio", name: `q-${q.id}`, value: i }), option)));
      form.append(block);
    });
    const submit = node("button", { type: "submit", class: "primary" }, "Grade assessment");
    form.append(node("div", { class: "toolbar" }, submit, button("Retake", () => { form.reset(); resultHost.replaceChildren(); setStatus(status, "Answers cleared. Try again."); form.querySelectorAll(".explanation").forEach(e => e.remove()); })), status);
    form.addEventListener("submit", async event => {
      event.preventDefault(); submit.disabled = true; setStatus(status, "Grading on the Python backend…");
      try {
        const answers = {};
        for (const q of selected) { const checked = form.querySelector(`input[name="q-${q.id}"]:checked`); if (checked) answers[q.id] = Number(checked.value); }
        const result = await post("/api/playground/assessment", { answers });
        if (token !== screenToken) return;
        if (!topicFilter) progress.assessment = result;
        else progress.topicAssessments[topicFilter] = result.topics[topicFilter];
        save();
        const visibleResults = result.results.filter(r => selected.some(q => q.id === r.id));
        const correct = visibleResults.filter(r => r.correct).length;
        resultHost.replaceChildren(node("div", { class: "notice" }, `Score: ${correct} / ${selected.length}. ${topicFilter ? "Topic practice saved separately; cumulative score unchanged." : "Latest cumulative score saved locally."}`));
        form.querySelectorAll(".explanation").forEach(e => e.remove());
        for (const row of visibleResults) {
          const question = questions.find(q => q.id === row.id);
          form.querySelector(`[data-question="${row.id}"]`).append(node("div", { class: "explanation" }, `${row.correct ? "Correct" : "Incorrect / unanswered"}. Answer: ${question.options[row.answer]}. ${row.explanation}`));
        }
        if (!topicFilter) resultHost.append(pretty(result.topics));
        setStatus(status, "Assessment graded. Review explanations before retaking.", "success");
      } catch (error) { setStatus(status, error.message, "error"); }
      finally { submit.disabled = false; }
    }); host.append(form, resultHost);
  } catch (error) { host.replaceChildren(node("div", { class: "status error" }, error.message)); }
}
const apiDefaults = {
  "/assets": { search: "", is_active: "", sort_by: "id", sort_order: "asc", page: "1", page_size: "10" },
  "/assets/health": { temperature: "45", pressure: "90", is_active: "true" },
  "/assets/sensor/retry": { max_attempts: "3", success_at: "2" },
  "/permissions/check": { role: "viewer", required: "read" },
  "/assets/lookup/{asset_id}": { asset_id: "101" },
  "/assets/validation": { readings: "45,85" }
};
function explorer() {
  content.append(heading("INSPECT THE CONTRACT", "API Explorer", "Call all 17 GET endpoints, inspect real HTTP responses and deliberately test invalid inputs. Repeated list parameters use comma-separated values."));
  const select = node("select", { "aria-label": "API endpoint", id: "api-endpoint" }, catalog.api_paths.map(path => node("option", { value: path }, `GET ${path}`)));
  const parameters = node("div", { class: "controls" }), output = node("div", { class: "empty", id: "api-output" }, "Execute a request to inspect the response.");
  const urlDisplay = node("pre", { class: "code", id: "request-url" }), status = node("div", { class: "status", role: "status", id: "api-status" });
  const prediction = node("textarea", { "aria-label": "Expected API JSON", placeholder: "Optional expected JSON response", rows: 3 });
  let getters = {}, lastURL = "", lastJSON = "", version = 0;
  function drawParams() {
    version++; parameters.replaceChildren(); getters = {}; prediction.value = "";
    for (const [key, value] of Object.entries(apiDefaults[select.value] || {})) {
      const input = node("input", { type: "text", value, "data-param": key });
      getters[key] = () => input.value; parameters.append(node("label", {}, key, input));
    }
    lastURL = ""; lastJSON = ""; urlDisplay.textContent = "No request yet";
    output.replaceChildren(node("span", {}, "Ready for a request.")); setStatus(status, "");
  }
  select.addEventListener("change", drawParams); drawParams();
  const run = button("Execute request →", async () => {
    const currentVersion = ++version; run.disabled = true; setStatus(status, "Loading API response…");
    const path = select.value, params = Object.fromEntries(Object.entries(getters).map(([key, getter]) => [key, getter()]));
    let resolved = path.replace("{asset_id}", encodeURIComponent(params.asset_id || ""));
    const query = new URLSearchParams();
    for (const [key, value] of Object.entries(params)) {
      if (key === "asset_id" || value === "") continue;
      if (["required", "readings"].includes(key)) value.split(",").forEach(item => query.append(key, item.trim()));
      else query.set(key, value);
    }
    if (query.size) resolved += `?${query}`;
    lastURL = location.origin + resolved; urlDisplay.textContent = lastURL;
    const started = performance.now();
    try {
      const response = await fetch(resolved, { signal: AbortSignal.timeout(15000) });
      const data = await response.json(), duration = performance.now() - started;
      if (version !== currentVersion || !output.isConnected) return;
      lastJSON = json(data); output.replaceChildren(pretty(data)); output.className = "";
      setStatus(status, `HTTP ${response.status} · ${duration.toFixed(1)} ms round trip`, response.ok ? "success" : "error");
      if (response.ok) { progress.api[path] = true; save(); }
      if (prediction.value.trim()) {
        let expected;
        try { expected = JSON.parse(prediction.value); } catch (_) { throw new Error("Response received, but expected output is invalid JSON."); }
        const comparison = await post("/api/playground/compare", { expected, actual: data });
        if (version === currentVersion) output.prepend(node("div", { class: `status ${comparison.passed ? "success" : "error"}` }, comparison.passed ? "PASS · expected and actual JSON match" : "FAIL · expected and actual JSON differ"));
      }
    } catch (error) { if (version === currentVersion) setStatus(status, error.message, "error"); }
    finally { run.disabled = false; }
  }, "primary");
  content.append(node("div", { class: "split" }, panel(node("h2", {}, "Request"), node("label", {}, "Endpoint", select), parameters, node("label", {}, "Expected JSON (optional)", prediction), node("div", { class: "toolbar" }, run, button("Reset parameters", drawParams)), status),
    panel(node("h2", {}, "Response"), urlDisplay, node("div", { class: "toolbar" }, button("Copy request URL", () => lastURL ? copy(lastURL) : toast("Execute a request first.")), button("Copy JSON", () => lastJSON ? copy(lastJSON) : toast("Execute a request first."))), output)));
}
function bars(records, label, value, maximum) {
  return node("div", {}, records.map(record => node("div", { class: "chart-row" }, node("span", {}, label(record)), node("div", { class: "chart-track" }, node("div", { class: "chart-bar", style: `width:${Math.max(0, Math.min(100, value(record) / maximum * 100))}%` })), node("span", {}, value(record)))));
}
async function assets() {
  const token = screenToken;
  content.append(heading("APPLY YOUR COLLECTION SKILLS", "Industrial asset dashboard", "A live view of four sample assets, powered by the existing FastAPI endpoints.", "EDUCATIONAL SIMULATION"));
  content.append(node("div", { class: "notice" }, "Sample data only. Sensor thresholds, retry behavior and client-supplied roles are educational simulations, not operational safety limits or trusted authorization."));
  const statsHost = node("div", { class: "metrics" }, node("p", { class: "loading" }, "Loading asset KPIs…")), charts = node("div", { class: "split" });
  const search = node("input", { type: "search", placeholder: "Search asset names", "aria-label": "Asset search", list: "asset-names" }), names = node("datalist", { id: "asset-names" });
  const active = node("select", { "aria-label": "Active status" }, node("option", { value: "" }, "All statuses"), node("option", { value: "true" }, "Active"), node("option", { value: "false" }, "Inactive"));
  const size = node("select", { "aria-label": "Page size" }, [2, 4, 10].map(n => node("option", { value: n }, `${n} per page`)));
  const tableHost = node("div", { class: "table-wrap" }), details = node("div", {}), tableStatus = node("div", { class: "status", role: "status" }), pagination = node("span", { class: "muted" });
  let page = 1, sortBy = "id", order = "asc", totalPages = 1, queryVersion = 0;
  async function loadTable() {
    const version = ++queryVersion; setStatus(tableStatus, "Loading assets…");
    try {
      const query = new URLSearchParams({ search: search.value, sort_by: sortBy, sort_order: order, page, page_size: size.value });
      if (active.value) query.set("is_active", active.value);
      const response = await request(`/assets?${query}`);
      if (token !== screenToken || version !== queryVersion) return;
      totalPages = response.total_pages;
      const table = node("table", {}), head = node("tr", {});
      for (const [key, label] of [["id", "ID"], ["name", "Asset"], ["temperature", "Temperature"], ["pressure", "Pressure"]]) {
        head.append(node("th", {}, button(label + (sortBy === key ? order === "asc" ? " ↑" : " ↓" : " ↕"), () => { order = sortBy === key && order === "asc" ? "desc" : "asc"; sortBy = key; page = 1; loadTable(); })));
      }
      head.append(node("th", {}, "Status"), node("th", {}, "Details")); table.append(node("thead", {}, head));
      const body = node("tbody", {});
      response.data.forEach(asset => body.append(node("tr", {}, node("td", {}, asset.id), node("td", {}, asset.name), node("td", {}, asset.temperature), node("td", {}, asset.pressure), node("td", {}, node("span", { class: "badge" }, asset.is_active ? "Active" : "Inactive")), node("td", {}, button("Inspect", async () => {
        try { const [record, health] = await Promise.all([request(`/assets/lookup/${asset.id}`), request(`/assets/health?temperature=${asset.temperature}&pressure=${asset.pressure}&is_active=${asset.is_active}`)]); details.replaceChildren(panel(node("h3", {}, "Asset details & health"), pretty({ record, health }))); }
        catch (error) { setStatus(tableStatus, error.message, "error"); }
      })))));
      table.append(body); tableHost.replaceChildren(response.data.length ? table : node("div", { class: "empty" }, "No assets match these filters."));
      pagination.textContent = `${response.total} assets · page ${page} of ${totalPages || 1}`;
      setStatus(tableStatus, "Asset response loaded.", "success");
    } catch (error) { if (version === queryVersion) setStatus(tableStatus, error.message, "error"); }
  }
  const filters = node("div", { class: "toolbar" }, node("label", {}, "Search", search, names), node("label", {}, "Activity", active), node("label", {}, "Page size", size), button("Apply filters", () => { page = 1; loadTable(); }));
  active.addEventListener("change", () => { page = 1; loadTable(); }); size.addEventListener("change", () => { page = 1; loadTable(); });
  search.addEventListener("keydown", event => { if (event.key === "Enter") { page = 1; loadTable(); } });
  content.append(statsHost, charts, panel(node("h2", {}, "Asset inventory"), filters, tableStatus, tableHost, node("div", { class: "toolbar" }, button("Previous page", () => { if (page > 1) { page--; loadTable(); } }), pagination, button("Next page", () => { if (page < totalPages) { page++; loadTable(); } }))), details);
  const additional = node("div", { class: "split" }); content.append(additional);
  try {
    const [dashboard, statistics, numbered, counts, options, groups, summary, healthMap, analytics, application, service] = await Promise.all([
      request("/dashboard"), request("/assets/temperature/statistics"), request("/assets/numbered"), request("/assets/status/counts"), request("/assets/filter-options"), request("/assets/groups"), request("/assets/summary"), request("/assets/health-map"), request("/assets/analytics"), request("/"), request("/health")]);
    if (token !== screenToken) return;
    statsHost.replaceChildren(metric("Total assets", dashboard.total_assets, `${dashboard.active_assets} active · ${dashboard.inactive_assets} inactive`), metric("Critical", dashboard.critical_assets, "Educational health classification"), metric("Average temperature", statistics.average, `Min ${statistics.minimum} · Max ${statistics.maximum}`), metric("Hottest asset", analytics.hottest_asset, `Temperature range ${statistics.range}`));
    charts.append(panel(node("h2", {}, "Temperature monitor"), node("small", {}, "Sample readings · bars scaled to 150"), bars(numbered, a => a.name, a => a.temperature, 150)), panel(node("h2", {}, "Status distribution"), bars(Object.entries(counts), a => a[0], a => a[1], Math.max(1, dashboard.total_assets))));
    names.replaceChildren(...options.names.map(name => node("option", { value: name })));
    for (const [title, data] of [["Application & service health", { application, service }], ["Asset groups", groups], ["Numbered records", numbered], ["Lightweight summary", summary], ["Health map", healthMap], ["Dynamic filter options", options], ["Temperature statistics", statistics]]) additional.append(panel(node("details", {}, node("summary", {}, title), pretty(data))));
  } catch (error) { statsHost.replaceChildren(node("div", { class: "status error" }, error.message)); }
  if (token !== screenToken) return;
  await loadTable();
  const simulator = panel(node("h2", {}, "Sensor & permission lab"), node("p", { class: "muted" }, "Each control calls the original GET API. Retry failure returns HTTP 503; denied permissions return granted=false."));
  const simulatorSelect = node("select", { "aria-label": "Asset simulator" }, [["/assets/lookup/{asset_id}", "Asset ID lookup"], ["/assets/sensor/retry", "Bounded sensor retry"], ["/permissions/check", "Role permissions"], ["/assets/validation", "Sensor validation"], ["/assets/health", "Health classification"]].map(([value, label]) => node("option", { value }, label)));
  const simulatorFields = node("div", { class: "controls" }), simulatorOutput = node("div", {}), simulatorStatus = node("div", { class: "status", role: "status" });
  let simulatorGetters = {};
  function updateSimulator() {
    simulatorFields.replaceChildren(); simulatorGetters = {};
    for (const [key, value] of Object.entries(apiDefaults[simulatorSelect.value])) { const input = node("input", { type: "text", value, "data-simulator": key }); simulatorFields.append(node("label", {}, key, input)); simulatorGetters[key] = () => input.value; }
  }
  simulatorSelect.addEventListener("change", updateSimulator); updateSimulator();
  simulator.append(simulatorSelect, simulatorFields, button("Run simulation", async () => {
    setStatus(simulatorStatus, "Loading simulation…");
    try {
      const values = Object.fromEntries(Object.entries(simulatorGetters).map(([key, getter]) => [key, getter()]));
      let path = simulatorSelect.value.replace("{asset_id}", encodeURIComponent(values.asset_id));
      const query = new URLSearchParams();
      for (const [key, value] of Object.entries(values)) { if (key !== "asset_id") { if (["required", "readings"].includes(key)) value.split(",").forEach(item => query.append(key, item.trim())); else query.set(key, value); } }
      path += query.size ? `?${query}` : "";
      const response = await request(path); simulatorOutput.replaceChildren(pretty(response)); setStatus(simulatorStatus, "Simulation response loaded.", "success");
    } catch (error) { simulatorOutput.replaceChildren(); setStatus(simulatorStatus, error.message, "error"); }
  }, "primary"), simulatorStatus, simulatorOutput); content.append(simulator);
}
function render() {
  screenToken++;
  const [screen, query] = (location.hash.slice(1) || "overview").split("?"); content.replaceChildren();
  document.querySelectorAll("nav a").forEach(link => { const current = link.dataset.screen === screen; link.classList.toggle("active", current); if (current) link.setAttribute("aria-current", "page"); else link.removeAttribute("aria-current"); });
  if (screen === "overview") overview();
  else if (screen === "assets") assets();
  else if (screen === "explorer") explorer();
  else if (screen === "assessment") assessment(new URLSearchParams(query).get("topic"));
  else if (catalog.topics.some(t => t.id === screen)) workbench(screen, screen === "challenge");
  else content.append(heading("PAGE NOT FOUND", "Choose a learning topic", "Use the navigation to return to the workbench."));
  window.scrollTo(0, 0);
}
async function init() {
  try {
    catalog = await request("/api/playground/catalog");
    $("#topic-nav").replaceChildren(...catalog.topics.map((topic, index) => node("a", { href: `#${topic.id}`, "data-screen": topic.id }, node("span", {}, String(index + 1).padStart(2, "0")), topic.title)));
    window.addEventListener("hashchange", render); render();
  } catch (error) { content.replaceChildren(heading("CONNECTION ERROR", "The workbench could not load", error.message), button("Try again", init, "primary")); }
}
init();
