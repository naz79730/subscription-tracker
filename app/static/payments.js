// Payments part of the page: upcoming payments, payment history and cost per category.
// Uses api(), run(), cell(), button() and refresh() from app.js.
const upcomingDays = document.getElementById("upcoming-days");
const historyFilter = document.getElementById("history-filter");

function emptyRow(tbody, columns, text) {
  const row = document.createElement("tr");
  cell(row, text).colSpan = columns;
  row.className = "empty";
  tbody.appendChild(row);
}

async function loadUpcoming() {
  const items = await api("/upcoming?days=" + upcomingDays.value);
  const rows = document.getElementById("upcoming-rows");
  rows.replaceChildren();
  if (items.length === 0) emptyRow(rows, 5, "Nothing to pay in this period.");
  for (const item of items) {
    const row = document.createElement("tr");
    if (item.overdue) row.className = "overdue";
    cell(row, item.name);
    cell(row, item.price.toFixed(2) + " PLN");
    cell(row, item.next_payment);
    cell(row, item.overdue ? "Overdue" : "Due");
    cell(row, "").append(button("Mark as paid", () => run(async () => {
      await api("/subscriptions/" + item.id + "/pay", "POST");
      await refresh(); // reloads the subscriptions and fires subscriptions-changed
    })));
    rows.appendChild(row);
  }
}

async function loadHistoryFilter() {
  const subscriptions = await api("/subscriptions");
  const current = historyFilter.value;
  historyFilter.replaceChildren(new Option("All", ""));
  subscriptions.forEach((s) => historyFilter.add(new Option(s.name, s.id)));
  // keep the selection if that subscription still exists
  historyFilter.value = subscriptions.some((s) => String(s.id) === current) ? current : "";
}

async function loadHistory() {
  const query = historyFilter.value ? "?subscription_id=" + historyFilter.value : "";
  const payments = await api("/payments" + query);
  const rows = document.getElementById("history-rows");
  rows.replaceChildren();
  if (payments.length === 0) emptyRow(rows, 3, "No payments yet.");
  for (const payment of payments) {
    const row = document.createElement("tr");
    cell(row, payment.paid_on);
    cell(row, payment.subscription);
    cell(row, payment.amount.toFixed(2) + " PLN");
    rows.appendChild(row);
  }
}

async function loadCategoryChart() {
  const items = await api("/spending-by-category");
  const chart = document.getElementById("category-chart");
  chart.replaceChildren();
  if (items.length === 0) {
    const text = document.createElement("p");
    text.className = "empty";
    text.textContent = "No active subscriptions.";
    chart.appendChild(text);
    return;
  }
  const max = Math.max(...items.map((i) => i.monthly_cost));
  for (const item of items) {
    const row = document.createElement("div");
    row.className = "bar-row";
    const label = document.createElement("span");
    label.className = "bar-label";
    label.textContent = item.category;
    const track = document.createElement("div");
    track.className = "bar-track";
    const bar = document.createElement("div");
    bar.className = "bar";
    bar.style.width = (item.monthly_cost / max) * 100 + "%";
    track.appendChild(bar);
    const value = document.createElement("span");
    value.className = "bar-value";
    value.textContent = item.monthly_cost.toFixed(2) + " PLN";
    row.append(label, track, value);
    chart.appendChild(row);
  }
}

async function loadPayments() {
  await loadUpcoming();
  await loadHistoryFilter();
  await loadHistory();
  await loadCategoryChart();
}

// app.js fires this after every change (and once when the page opens)
document.addEventListener("subscriptions-changed", () => run(loadPayments));
upcomingDays.addEventListener("change", () => run(loadUpcoming));
historyFilter.addEventListener("change", () => run(loadHistory));
