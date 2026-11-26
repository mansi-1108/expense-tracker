const $ = (id) => document.getElementById(id);
let editingId = null;
let chart = null;

const money = (n) =>
  "₹" + Number(n).toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const today = () => new Date().toLocaleDateString("en-CA"); // YYYY-MM-DD

function showMessage(text, type = "success") {
  const box = $("message");
  box.textContent = text;
  box.className = "message " + type;
  setTimeout(() => box.classList.add("hidden"), 3500);
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let msg = "Something went wrong";
    try {
      const err = await res.json();
      msg = typeof err.detail === "string" ? err.detail : err.detail.map((e) => e.msg).join(", ");
    } catch (_) {}
    throw new Error(msg);
  }
  return res.status === 204 ? null : res.json();
}

/* ---------- Categories ---------- */
async function loadCategories() {
  const categories = await api("/categories/");

  const formOptions = categories.length
    ? categories.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("")
    : '<option value="">Add a category first</option>';
  const currentForm = $("categorySelect").value;
  $("categorySelect").innerHTML = formOptions;
  if (currentForm) $("categorySelect").value = currentForm;

  const currentFilter = $("filterCategory").value;
  $("filterCategory").innerHTML =
    '<option value="">All categories</option>' +
    categories.map((c) => `<option value="${c.id}">${esc(c.name)}</option>`).join("");
  $("filterCategory").value = currentFilter;
}

$("categoryForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    await api("/categories/", {
      method: "POST",
      body: JSON.stringify({ name: $("categoryName").value.trim() }),
    });
    $("categoryName").value = "";
    await loadCategories();
    showMessage("Category added");
  } catch (err) {
    showMessage(err.message, "error");
  }
});

/* ---------- Expenses ---------- */
function filterParams() {
  const p = new URLSearchParams();
  if ($("filterCategory").value) p.set("category_id", $("filterCategory").value);
  if ($("filterStart").value) p.set("start_date", $("filterStart").value);
  if ($("filterEnd").value) p.set("end_date", $("filterEnd").value);
  return p;
}

async function loadExpenses() {
  const params = filterParams();
  params.set("limit", "200");
  const expenses = await api("/expenses/?" + params.toString());

  $("expenseBody").innerHTML = expenses
    .map(
      (x) => `
      <tr>
        <td>${esc(x.expense_date)}</td>
        <td>${esc(x.title)}${x.notes ? `<div class="sub">${esc(x.notes)}</div>` : ""}</td>
        <td><span class="tag">${esc(x.category.name)}</span></td>
        <td class="num">${money(x.amount)}</td>
        <td class="actions">
          <button class="btn small" onclick="startEdit(${x.id})">Edit</button>
          <button class="btn small danger" onclick="removeExpense(${x.id})">Delete</button>
        </td>
      </tr>`
    )
    .join("");
  $("emptyMsg").classList.toggle("hidden", expenses.length > 0);

  const total = expenses.reduce((sum, x) => sum + Number(x.amount), 0);
  $("totalAmount").textContent = money(total);
  $("totalCount").textContent = expenses.length;
}

async function loadSummary() {
  const params = filterParams();
  params.delete("category_id"); // summary is always across categories
  const summary = await api("/expenses/summary?" + params.toString());

  const top = summary.slice().sort((a, b) => Number(b.total) - Number(a.total))[0];
  $("topCategory").textContent = top ? top.category : "-";

  $("noChart").classList.toggle("hidden", summary.length > 0);
  $("chart").classList.toggle("hidden", summary.length === 0);
  if (typeof Chart === "undefined") return; // offline: skip chart

  if (chart) chart.destroy();
  if (summary.length === 0) return;
  chart = new Chart($("chart"), {
    type: "doughnut",
    data: {
      labels: summary.map((s) => s.category),
      datasets: [{ data: summary.map((s) => Number(s.total)) }],
    },
    options: { plugins: { legend: { position: "bottom" } } },
  });
}

async function refresh() {
  try {
    await Promise.all([loadExpenses(), loadSummary()]);
  } catch (err) {
    showMessage(err.message, "error");
  }
}

/* ---------- Add / Edit / Delete ---------- */
function resetForm() {
  editingId = null;
  $("expenseForm").reset();
  $("expenseDate").value = today();
  $("formTitle").textContent = "Add Expense";
  $("saveBtn").textContent = "Add Expense";
  $("cancelBtn").classList.add("hidden");
}

$("expenseForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    title: $("title").value.trim(),
    amount: Number($("amount").value),
    expense_date: $("expenseDate").value,
    category_id: Number($("categorySelect").value),
    notes: $("notes").value.trim() || null,
  };
  try {
    if (editingId) {
      await api(`/expenses/${editingId}`, { method: "PUT", body: JSON.stringify(payload) });
      showMessage("Expense updated");
    } else {
      await api("/expenses/", { method: "POST", body: JSON.stringify(payload) });
      showMessage("Expense added");
    }
    resetForm();
    refresh();
  } catch (err) {
    showMessage(err.message, "error");
  }
});

async function startEdit(id) {
  try {
    const x = await api(`/expenses/${id}`);
    editingId = id;
    $("title").value = x.title;
    $("amount").value = x.amount;
    $("expenseDate").value = x.expense_date;
    $("categorySelect").value = x.category.id;
    $("notes").value = x.notes || "";
    $("formTitle").textContent = "Edit Expense";
    $("saveBtn").textContent = "Save Changes";
    $("cancelBtn").classList.remove("hidden");
    window.scrollTo({ top: 0, behavior: "smooth" });
  } catch (err) {
    showMessage(err.message, "error");
  }
}

async function removeExpense(id) {
  if (!confirm("Delete this expense?")) return;
  try {
    await api(`/expenses/${id}`, { method: "DELETE" });
    showMessage("Expense deleted");
    if (editingId === id) resetForm();
    refresh();
  } catch (err) {
    showMessage(err.message, "error");
  }
}

$("cancelBtn").addEventListener("click", resetForm);

/* ---------- Filters ---------- */
["filterCategory", "filterStart", "filterEnd"].forEach((id) =>
  $(id).addEventListener("change", refresh)
);
$("clearFilters").addEventListener("click", () => {
  $("filterCategory").value = "";
  $("filterStart").value = "";
  $("filterEnd").value = "";
  refresh();
});

/* ---------- Init ---------- */
(async function init() {
  $("expenseDate").value = today();
  try {
    await loadCategories();
  } catch (err) {
    showMessage(err.message, "error");
  }
  refresh();
})();