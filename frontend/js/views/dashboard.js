import { api } from "../api.js";
import { escapeHtml, formatMoney, formatPct, notify } from "../ui.js";

let doughnutChart = null;
let trendChart = null;

export async function renderDashboard(container, month) {
  container.innerHTML = `<div class="card">Loading dashboard…</div>`;
  try {
    const [data, budget] = await Promise.all([api.dashboard(month), api.getBudget(month)]);
    const cats = data.category_breakdown || {};
    const recent = (data.recent_transactions || []).slice(0, 6);

    container.innerHTML = `
      <section class="grid-cards">
        <div class="card"><div class="kpi-label">Income</div><div class="kpi-value">${formatMoney(data.income)}</div></div>
        <div class="card"><div class="kpi-label">Expenses</div><div class="kpi-value">${formatMoney(data.expenses)}</div></div>
        <div class="card"><div class="kpi-label">Balance</div><div class="kpi-value">${formatMoney(data.balance)}</div></div>
        <div class="card"><div class="kpi-label">Month Savings</div><div class="kpi-value">${formatMoney(data.month_savings)}</div></div>
        <div class="card"><div class="kpi-label">Savings Goal</div><div class="kpi-value">${formatMoney(data.savings_goal)} (${formatPct(data.savings_goal_progress_pct)})</div></div>
        <div class="card"><div class="kpi-label">Spendable Remaining</div><div class="kpi-value">${formatMoney(data.spendable_remaining)} (${formatPct(data.budget_used_pct)})</div></div>
      </section>

      <section class="grid-2">
        <div class="card">
          <h2>Category Breakdown</h2>
          <canvas id="cat-chart" height="220"></canvas>
        </div>
        <div class="card">
          <h2>6-Month Trend</h2>
          <canvas id="trend-chart" height="220"></canvas>
        </div>
      </section>

      <section class="card">
        <h2>Monthly Budget & Savings Goal</h2>
        <form id="budget-form" class="grid-cards">
          <div class="field">
            <label for="budget-income">Planned Monthly Income (PKR)</label>
            <input id="budget-income" type="number" step="0.01" min="0" value="${budget.monthly_income ?? 0}" />
          </div>
          <div class="field">
            <label for="budget-goal">Savings Goal (PKT)</label>
            <input id="budget-goal" type="number" step="0.01" min="0" value="${budget.savings_goal ?? 0}" />
          </div>
          <div class="field" style="justify-content:flex-end;">
            <button class="btn" type="submit">Save Budget</button>
          </div>
        </form>
      </section>

      <section class="card">
        <h2>Recent Transactions</h2>
        ${
          recent.length === 0
            ? `<p class="kpi-label">No transactions for ${escapeHtml(month)} yet.</p>`
            : `<div class="table-wrap"><table>
                <thead><tr><th>Type</th><th>Description</th><th>Category</th><th>Date</th><th>Amount</th></tr></thead>
                <tbody>
                  ${recent.map(t => `
                    <tr>
                      <td>${escapeHtml(t.type)}</td>
                      <td>${escapeHtml(t.description)}</td>
                      <td>${escapeHtml(t.category || "—")}</td>
                      <td>${escapeHtml(t.date)}</td>
                      <td>${formatMoney(t.amount)}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table></div>`
        }
      </section>
    `;

    container.querySelector("#budget-form")?.addEventListener("submit", async e => {
      e.preventDefault();
      await api.saveBudget({
        month,
        monthly_income: Number(container.querySelector("#budget-income").value || 0),
        savings_goal: Number(container.querySelector("#budget-goal").value || 0)
      });
      notify("Budget saved");
      await renderDashboard(container, month);
    });

    if (window.Chart) {
      doughnutChart?.destroy();
      trendChart?.destroy();
      const labels = ["needs", "wants", "culture", "unexpected"];
      const values = labels.map(k => Number(cats[k]?.amount || 0));
      doughnutChart = new window.Chart(container.querySelector("#cat-chart"), {
        type: "doughnut",
        data: {
          labels,
          datasets: [{ data: values, backgroundColor: ["#47765E", "#A94742", "#B77936", "#777B73"] }]
        }
      });

      const trend = data.trend || [];
      trendChart = new window.Chart(container.querySelector("#trend-chart"), {
        type: "line",
        data: {
          labels: trend.map(x => x.month),
          datasets: [
            { label: "Income", data: trend.map(x => x.income), borderColor: "#47765E", tension: 0.2 },
            { label: "Expenses", data: trend.map(x => x.expenses), borderColor: "#A94742", tension: 0.2 }
          ]
        }
      });
    }
  } catch (err) {
    container.innerHTML = `<div class="card">Failed to load dashboard: ${escapeHtml(err.message)}</div>`;
  }
}
