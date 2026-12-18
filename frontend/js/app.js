import { api } from "./api.js";
import { renderDashboard } from "./views/dashboard.js";
import { escapeHtml } from "./ui.js";

const content = document.querySelector("#app-content");
const pageTitle = document.querySelector("#page-title");
const monthPicker = document.querySelector("#month-picker");
const apiStatus = document.querySelector("#api-status");
const modeBadge = document.querySelector("#mode-badge");
const navButtons = document.querySelectorAll(".nav-btn");

const pages = {
  dashboard: "Dashboard",
  journal: "Journal",
  insights: "AI Insights",
  coach: "Kakeibo Coach",
  purchase: "Before You Spend",
  reflection: "Monthly Reflection"
};

let currentPage = "dashboard";

async function checkBackend() {
  try {
    const health = await api.health();

    apiStatus.textContent =
      health.status === "ok" ? "API Connected" : "Database Issue";

    modeBadge.textContent = "Backend API";
  } catch (error) {
    apiStatus.textContent = "API Offline";
    modeBadge.textContent = "Connection Error";
  }
}

async function loadPage(page) {
  if (!pages[page]) return;

  currentPage = page;
  pageTitle.textContent = pages[page];

  navButtons.forEach(button => {
    button.classList.toggle(
      "is-active",
      button.dataset.page === page
    );
  });

  const month = monthPicker.value;

  if (page === "dashboard") {
    await renderDashboard(content, month);
    return;
  }

  content.innerHTML = `
    <section class="card">
      <h2>${escapeHtml(pages[page])}</h2>
      <p>This section is under development.</p>
    </section>
  `;
}

navButtons.forEach(button => {
  button.addEventListener("click", () => {
    loadPage(button.dataset.page);
  });
});

monthPicker.addEventListener("change", () => {
  if (monthPicker.value) {
    loadPage(currentPage);
  }
});

async function initializeApp() {
  await checkBackend();
  await loadPage("dashboard");
}

initializeApp();
