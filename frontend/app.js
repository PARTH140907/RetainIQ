let customers = [];

const byId = (id) => document.getElementById(id);
const money = (n) => "£" + n.toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

// Customers matching the search box and the risk filter
function visible() {
  const id = byId("search").value.trim();
  const category = byId("filter").value;
  return customers
    .filter((c) => String(c["Customer ID"]).includes(id))
    .filter((c) => !category || c.category === category);
}

function render() {
  byId("rows").innerHTML = visible()
    .slice(0, 50) // show the top 50 matches
    .map((c) => `<tr><td>${c["Customer ID"]}</td>
      <td>${(c.probability * 100).toFixed(1)}%</td>
      <td><span class="pill ${c.category}">${c.category}</span></td>
      <td>${money(c.monetary)}</td><td>${c.priority.toFixed(0)}</td></tr>`)
    .join("");
}

function showStats() {
  const sum = (key) => customers.reduce((total, c) => total + c[key], 0);
  byId("total").textContent = customers.length.toLocaleString("en-GB");
  byId("avg").textContent = ((sum("probability") / customers.length) * 100).toFixed(1) + "%";
  byId("spend").textContent = "£" + Intl.NumberFormat("en-GB",
    { notation: "compact", maximumFractionDigits: 1 }).format(sum("monetary"));
  byId("high").textContent = customers.filter((c) => c.category === "High").length.toLocaleString("en-GB");
}

function drawChart() {
  const labels = ["Low", "Medium", "High"];
  const counts = labels.map((l) => customers.filter((c) => c.category === l).length);

  // Writes each count above its bar
  const barLabels = {
    id: "barLabels",
    afterDatasetsDraw(chart) {
      const { ctx } = chart;
      ctx.save();
      ctx.fillStyle = "#17323b";
      ctx.font = "600 13px system-ui";
      ctx.textAlign = "center";
      chart.getDatasetMeta(0).data.forEach((bar, i) =>
        ctx.fillText(counts[i].toLocaleString("en-GB") + " customers", bar.x, bar.y - 8));
      ctx.restore();
    },
  };

  new Chart(byId("chart"), {
    type: "bar",
    data: { labels, datasets: [{ data: counts, borderRadius: 8,
      backgroundColor: ["#4caf82", "#efab45", "#d1544a"] }] },
    options: { maintainAspectRatio: false, plugins: { legend: { display: false } },
      scales: { y: { beginAtZero: true, grace: "12%" }, x: { grid: { display: false } } } },
    plugins: [barLabels],
  });
}

// Downloads the customers currently matching the search and filter
function exportCsv() {
  const keys = ["Customer ID", "probability", "category", "monetary", "priority"];
  const lines = [keys.join(","), ...visible().map((c) => keys.map((k) => c[k]).join(","))];
  const link = document.createElement("a");
  link.href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "text/csv" }));
  link.download = "retainiq_customers.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

byId("search").addEventListener("input", render);
byId("filter").addEventListener("change", render);
byId("export").addEventListener("click", exportCsv);

document.querySelectorAll("th[data-key]").forEach((th) => {
  th.addEventListener("click", () => {
    const key = th.dataset.key;
    customers.sort((a, b) => b[key] - a[key]); // highest first
    render();
  });
});

fetch("/api/customers")
  .then((res) => res.json())
  .then((data) => {
    customers = data.sort((a, b) => b.priority - a.priority);
    showStats();
    render();
    drawChart();
  })
  .catch(() => {
    byId("rows").innerHTML = '<tr><td colspan="5">Could not load customers.</td></tr>';
  });