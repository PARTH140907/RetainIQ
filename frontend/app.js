let customers = [];

function render() {
  const id = document.getElementById("search").value.trim();
  const category = document.getElementById("filter").value;

  document.getElementById("rows").innerHTML = customers
    .filter((c) => String(c["Customer ID"]).includes(id))
    .filter((c) => !category || c.category === category)
    .slice(0, 50) // show the top 50 matches
    .map((c) => `<tr><td>${c["Customer ID"]}</td>
      <td>${(c.probability * 100).toFixed(1)}%</td><td>${c.category}</td>
      <td>£${c.monetary.toFixed(2)}</td><td>${c.priority.toFixed(0)}</td></tr>`)
    .join("");
}

document.getElementById("search").addEventListener("input", render);
document.getElementById("filter").addEventListener("change", render);

fetch("/api/customers")
  .then((res) => res.json())
  .then((data) => { customers = data; render(); });