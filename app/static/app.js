const form = document.getElementById("subscription-form");
const filter = document.getElementById("filter");
const message = document.getElementById("message");
let editingId = null;

// One helper for every call to our REST API
async function api(path, method = "GET", body) {
  const response = await fetch("/api" + path, {
    method,
    headers: body ? { "Content-Type": "application/json" } : {},
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === "string" ? error.detail : "Please check the form values");
  }
  return response.status === 204 ? null : response.json();
}

// Run an action and show its error instead of failing silently
async function run(action) {
  message.textContent = "";
  try {
    await action();
  } catch (error) {
    message.textContent = error.message;
  }
}

function cell(row, text) {
  const td = document.createElement("td");
  td.textContent = text;
  row.appendChild(td);
  return td;
}

function button(label, onClick) {
  const element = document.createElement("button");
  element.type = "button";
  element.textContent = label;
  element.addEventListener("click", onClick);
  return element;
}

async function loadCategories() {
  const categories = await api("/categories");
  for (const [select, emptyText] of [[form.category_id, "No category"], [filter, "All"]]) {
    const current = select.value;
    select.replaceChildren(new Option(emptyText, ""));
    categories.forEach((c) => select.add(new Option(c.name, c.id)));
    select.value = current;
  }
}

async function loadSubscriptions() {
  const query = filter.value ? "?category_id=" + filter.value : "";
  const items = await api("/subscriptions" + query);
  const rows = document.getElementById("rows");
  rows.replaceChildren();
  for (const item of items) {
    const row = document.createElement("tr");
    if (!item.active) row.className = "inactive";
    cell(row, item.name);
    cell(row, item.price.toFixed(2) + " PLN");
    cell(row, item.billing_cycle);
    cell(row, item.next_payment);
    cell(row, item.category ?? "-");
    cell(row, "").append(
      button("Edit", () => startEdit(item)),
      button("Delete", () => run(async () => {
        if (!confirm("Delete " + item.name + "?")) return;
        await api("/subscriptions/" + item.id, "DELETE");
        await refresh();
      })),
    );
    rows.appendChild(row);
  }
}

async function loadSummary() {
  const summary = await api("/summary");
  document.getElementById("monthly-total").textContent = summary.monthly_total.toFixed(2) + " PLN";
  document.getElementById("yearly-total").textContent = summary.yearly_total.toFixed(2) + " PLN";
  document.getElementById("active-count").textContent = summary.active_count;
}

async function refresh() {
  await loadSubscriptions();
  await loadSummary();
  // Other files (for example payments.js) can listen for this event
  document.dispatchEvent(new CustomEvent("subscriptions-changed"));
}

function startEdit(item) {
  editingId = item.id;
  document.getElementById("form-title").textContent = "Edit subscription";
  form.elements.name.value = item.name;
  form.price.value = item.price;
  form.billing_cycle.value = item.billing_cycle;
  form.next_payment.value = item.next_payment;
  form.category_id.value = item.category_id ?? "";
  form.active.checked = item.active;
}

function stopEdit() {
  editingId = null;
  document.getElementById("form-title").textContent = "Add subscription";
  form.reset();
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    const body = {
      name: form.elements.name.value,
      price: Number(form.price.value),
      billing_cycle: form.billing_cycle.value,
      next_payment: form.next_payment.value,
      category_id: form.category_id.value ? Number(form.category_id.value) : null,
      active: form.active.checked,
    };
    if (editingId) await api("/subscriptions/" + editingId, "PUT", body);
    else await api("/subscriptions", "POST", body);
    stopEdit();
    await refresh();
  });
});

document.getElementById("cancel").addEventListener("click", stopEdit);
filter.addEventListener("change", () => run(loadSubscriptions));
document.getElementById("category-form").addEventListener("submit", (event) => {
  event.preventDefault();
  run(async () => {
    await api("/categories", "POST", { name: event.target.elements.name.value });
    event.target.reset();
    await loadCategories();
  });
});

run(async () => {
  await loadCategories();
  await refresh();
});
