const byId = (id) => document.getElementById(id);
const LIMIT = 10;
const LEVELS = ["High", "Medium", "Low"];
const money = (n) => "£" + n.toLocaleString("en-GB",
  { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const compact = (n) => "£" + Intl.NumberFormat("en-GB",
  { notation: "compact", maximumFractionDigits: 1 }).format(n);
const count = (n) => n.toLocaleString("en-GB");
const percent = (p) => `${(p * 100).toFixed(1)}%`;

let token = null;   // kept in memory only: a page refresh logs you out
let page = 1;
let latestLoad = 0;
let openCustomer = null;

// textContent (and append with strings) never runs data as HTML
function el(tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  element.className = className;
  return element;
}

function bar(share, level = "") {
  const track = el("span", "", `track ${level}`);
  const fill = el("i");
  fill.style.width = percent(share);
  track.append(fill);
  return track;
}

async function api(path) {
  const res = await fetch(`/api/v2/${path}`,
    { headers: { Authorization: `Bearer ${token}` } });
  if (res.status === 401) {
    showLogin("Your session ended. Please log in again.");
    throw new Error("Logged out");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error ?? `Request failed (${res.status})`);
  }
  return res;
}
const getJson = async (path) => (await api(path)).json();

function showError(error) {
  byId("message").textContent = error.message;
  byId("message").hidden = false;
}

function showLogin(text) {
  token = null;
  if (byId("profile").open) byId("profile").close();
  byId("app").hidden = true;
  byId("signin").hidden = false;
  byId("login-message").textContent = text;
}

// The filters chosen on screen, shared by the table and the export
function filterQuery() {
  const query = new URLSearchParams();
  if (byId("category").value) query.set("category", byId("category").value);
  const id = byId("search").value.trim();
  if (id) query.set("id", id);
  return query;
}

async function loadCustomers() {
  const request = ++latestLoad;
  byId("message").hidden = true;
  const query = filterQuery();
  query.set("page", page);
  query.set("limit", LIMIT);
  const data = await getJson(`customers?${query}`);
  if (request !== latestLoad) return;   // a newer search has started

  byId("rows").replaceChildren(...data.customers.map((c) => {
    const row = el("tr");
    const button = el("button", c.customer_id);
    button.addEventListener("click", () => showProfile(c).catch(showError));
    const risk = el("div", "", "risk");
    risk.append(bar(c.probability, c.category), percent(c.probability));
    for (const value of [button, risk, el("span", c.category, `pill ${c.category}`),
                         money(c.monetary), c.segment, c.action]) {
      row.insertCell().append(value);
    }
    return row;
  }));
  if (!data.customers.length) {
    const row = el("tr");
    const cell = row.insertCell();
    cell.colSpan = 6;
    cell.textContent = "No customers match these filters.";
    byId("rows").append(row);
  }

  const pages = Math.max(1, Math.ceil(data.total / LIMIT));
  byId("info").textContent = `Page ${page} of ${pages} · ${count(data.total)} customers`;
  byId("prev").disabled = page <= 1;
  byId("next").disabled = page >= pages;
}

// Segment table, plus the headline numbers added up from the segments
async function loadSummary() {
  const [segments, ...totals] = await Promise.all([
    getJson("segments"),
    ...LEVELS.map((level) => getJson(`customers?limit=1&category=${level}`)),
  ]);
  const sum = (value) => segments.reduce((total, s) => total + value(s), 0);
  const customers = sum((s) => s.customers);

  byId("total").textContent = count(customers);
  byId("average").textContent = customers
    ? percent(sum((s) => s.average_risk * s.customers) / customers) : "–";
  byId("spend").textContent = compact(sum((s) => s.spend));
  byId("high").textContent = count(sum((s) => s.high_risk));

  byId("distribution").replaceChildren(...LEVELS.map((level, i) => {
    const share = customers ? totals[i].total / customers : 0;
    const row = el("div", "", "dist");
    row.append(el("span", level), bar(share, level),
      el("span", `${count(totals[i].total)} (${Math.round(share * 100)}%)`, "muted"));
    return row;
  }));

  byId("segments").replaceChildren(...segments.map((s) => {
    const row = el("tr");
    for (const value of [s.segment, count(s.customers), percent(s.average_risk),
                         count(s.high_risk), compact(s.spend)]) {
      row.insertCell().append(value);
    }
    return row;
  }));
}

async function loadModel() {
  const model = await getJson("model");
  const date = new Date(model.test_prediction_date).toLocaleDateString("en-GB",
    { day: "numeric", month: "long", year: "numeric", timeZone: "UTC" });
  byId("subtitle").textContent = `Scored as of ${date} · historical snapshot · ` +
    "risk means no purchase in the next 90 days";
  byId("model-info").textContent = `Version ${model.version}, ${model.algorithm}, ` +
    `tested on ${date}`;

  const labels = { pr_auc: "PR-AUC", roc_auc: "ROC-AUC",
    precision_at_10: "Precision in top 10%", recall_at_10: "Recall in top 10%",
    brier: "Brier score (lower is better)" };
  byId("metrics").replaceChildren(...Object.entries(labels).map(([key, label]) => {
    const box = el("div");
    box.append(el("span", label, "muted"), el("strong", model.test_metrics[key].toFixed(3)));
    return box;
  }));
  byId("limitations").replaceChildren(...model.limitations.map((text) => el("li", text)));
}

// Side panel: why this customer is ranked here, and how the risk has changed
async function showProfile(c) {
  openCustomer = c.customer_id;
  byId("profile-title").textContent = `Customer ${c.customer_id}`;
  const reasons = el("ul");
  reasons.append(...c.reasons.map((r) => el("li", `${r.factor}: ${r.effect}`)));
  byId("profile-body").replaceChildren(
    el("span", `${c.category} risk · ${percent(c.probability)}`, `pill ${c.category}`),
    el("h3", "Suggested action"), el("p", `${c.action}. ${c.why}.`),
    el("h3", "Main factors in the model's estimate"), reasons);
  byId("profile").showModal();

  const history = await getJson(`history?id=${c.customer_id}`);
  if (openCustomer !== c.customer_id) return;   // another profile was opened
  const list = el("ul");
  list.append(...history.map((h) => el("li",
    `${h.date}: ${percent(h.probability)} (${h.category}), spend ${money(h.monetary)}`)));
  byId("profile-body").append(el("h3", "Prediction history"), list);
}

byId("login").addEventListener("submit", async (event) => {
  event.preventDefault();
  byId("login-message").textContent = "";
  try {
    const res = await fetch("/api/v2/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: byId("email").value,
                             password: byId("password").value }),
    });
    const data = await res.json();
    if (!res.ok) { byId("login-message").textContent = data.error; return; }
    token = data.token;
  } catch {
    byId("login-message").textContent = "Cannot reach the server.";
    return;
  }
  page = 1;
  byId("password").value = "";
  byId("search").value = "";
  byId("category").value = "";
  byId("signin").hidden = true;
  byId("app").hidden = false;
  Promise.all([loadModel(), loadSummary(), loadCustomers()]).catch(showError);
});

function reload() { loadCustomers().catch(showError); }
function search() { page = 1; reload(); }
byId("category").addEventListener("change", search);
byId("find").addEventListener("click", search);
byId("search").addEventListener("keydown", (event) => {
  if (event.key === "Enter") search();
});
byId("prev").addEventListener("click", () => { page -= 1; reload(); });
byId("next").addEventListener("click", () => { page += 1; reload(); });
byId("close").addEventListener("click", () => byId("profile").close());
byId("logout").addEventListener("click", () => showLogin(""));

byId("export").addEventListener("click", async () => {
  try {
    const res = await api(`export?${filterQuery()}`);
    const link = el("a");
    link.href = URL.createObjectURL(await res.blob());
    link.download = "retainiq_customers.csv";
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (error) {
    showError(error);
  }
});
