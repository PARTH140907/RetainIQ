const byId = (id) => document.getElementById(id);
const LIMIT = 20;
const money = (n) => "£" + n.toLocaleString("en-GB",
  { minimumFractionDigits: 2, maximumFractionDigits: 2 });
let token = null;   // kept in memory only: a page refresh logs you out
let page = 1;

function showProfile(c) {
  const add = (tag, text) => {
    const element = document.createElement(tag);
    element.textContent = text;
    byId("profile").append(element);
  };
  byId("profile").replaceChildren();
  add("h2", `Customer ${c.customer_id}`);
  add("p", `${c.action}. ${c.why}.`);
  add("h3", "Main factors in the model's estimate");
  for (const r of c.reasons) add("p", `${r.factor}: ${r.effect}`);
  byId("profile").scrollIntoView();
  showHistory(c.customer_id);
}

async function showHistory(id) {
  const heading = byId("profile").firstChild;
  const res = await fetch(`/api/v2/history?id=${id}`,
    { headers: { Authorization: `Bearer ${token}` } });
  // Stop if another profile was opened while we were waiting
  if (byId("profile").firstChild !== heading) return;

  const add = (tag, text) => {
    const element = document.createElement(tag);
    element.textContent = text;
    byId("profile").append(element);
  };
  if (!res.ok) return add("p", `History failed (${res.status})`);

  add("h3", "Prediction history");
  for (const h of await res.json()) {
    add("p", `${h.date}: risk ${(h.probability * 100).toFixed(1)}% ` +
      `(${h.category}), spend ${money(h.monetary)}`);
  }
}

function showLogin(text) {
  token = null;
  byId("app").hidden = true;
  byId("login").hidden = false;
  byId("message").textContent = text;
}

// The filters chosen on screen, shared by the table and the export
function filterQuery() {
  const query = new URLSearchParams();
  if (byId("category").value) query.set("category", byId("category").value);
  const id = byId("search").value.trim();
  if (id) query.set("id", id);
  return query;
}

async function load() {
  const query = filterQuery();
  query.set("page", page);
  query.set("limit", LIMIT);

  const res = await fetch(`/api/v2/customers?${query}`,
    { headers: { Authorization: `Bearer ${token}` } });
  if (res.status === 401) return showLogin("Please log in again.");
  const data = await res.json();
  if (!res.ok) { byId("message").textContent = data.error; return; }

  byId("profile").replaceChildren();
  byId("rows").replaceChildren(...data.customers.map((c) => {
    const row = document.createElement("tr");
    const cells = [c.customer_id, `${(c.probability * 100).toFixed(1)}%`,
      money(c.monetary), c.segment, c.action];
    for (const value of cells) {
      // textContent never runs data as HTML
      row.insertCell().textContent = value;
    }
    // A real button, so the profile also opens from the keyboard
    const button = document.createElement("button");
    button.textContent = c.customer_id;
    button.addEventListener("click", () => showProfile(c));
    row.cells[0].replaceChildren(button);
    return row;
  }));

  const pages = Math.max(1, Math.ceil(data.total / LIMIT));
  byId("info").textContent = `Page ${page} of ${pages} (${data.total} customers)`;
  byId("prev").disabled = page <= 1;
  byId("next").disabled = page >= pages;
  byId("message").textContent = "";
}

async function loadSegments() {
  const res = await fetch("/api/v2/segments",
    { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) {
    byId("message").textContent = `Segments failed (${res.status})`;
    return;
  }

  byId("segments").replaceChildren(...(await res.json()).map((s) => {
    const row = document.createElement("tr");
    const cells = [s.segment, s.customers,
      `${(s.average_risk * 100).toFixed(1)}%`, s.high_risk, money(s.spend)];
    for (const value of cells) row.insertCell().textContent = value;
    return row;
  }));
}

byId("login").addEventListener("submit", async (event) => {
  event.preventDefault();
  const res = await fetch("/api/v2/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email: byId("email").value,
                           password: byId("password").value }),
  });
  const data = await res.json();
  if (!res.ok) { byId("message").textContent = data.error; return; }

  token = data.token;
  page = 1;
  byId("password").value = "";
  byId("login").hidden = true;
  byId("app").hidden = false;
  await load();
  await loadModel();
  await loadSegments();
});

byId("category").addEventListener("change", () => { page = 1; load(); });
byId("prev").addEventListener("click", () => { page -= 1; load(); });
byId("next").addEventListener("click", () => { page += 1; load(); });

function search() { page = 1; load(); }
byId("find").addEventListener("click", search);
byId("search").addEventListener("keydown", (event) => {
  if (event.key === "Enter") search();
});

byId("export").addEventListener("click", async () => {
  const res = await fetch(`/api/v2/export?${filterQuery()}`,
    { headers: { Authorization: `Bearer ${token}` } });
  if (res.status === 401) return showLogin("Please log in again.");
  if (!res.ok) { byId("message").textContent = (await res.json()).error; return; }

  const link = document.createElement("a");
  link.href = URL.createObjectURL(await res.blob());
  link.download = "retainiq_v2.csv";
  link.click();
  URL.revokeObjectURL(link.href);
});

async function loadModel() {
  const res = await fetch("/api/v2/model",
    { headers: { Authorization: `Bearer ${token}` } });
  if (!res.ok) {
    byId("message").textContent = `Model details failed (${res.status})`;
    return;
  }
  const model = await res.json();

  byId("model-info").textContent = `Version ${model.version}, ${model.algorithm}, ` +
    `tested on ${model.test_prediction_date}`;

  const labels = { pr_auc: "PR-AUC", roc_auc: "ROC-AUC",
    precision_at_10: "Precision in top 10%", recall_at_10: "Recall in top 10%",
    brier: "Brier score (lower is better)" };
  byId("metrics").replaceChildren(...Object.entries(labels).map(([key, label]) => {
    const row = document.createElement("tr");
    row.insertCell().textContent = label;
    row.insertCell().textContent = model.test_metrics[key].toFixed(3);
    return row;
  }));

  byId("limitations").replaceChildren(...model.limitations.map((text) => {
    const item = document.createElement("li");
    item.textContent = text;
    return item;
  }));
}