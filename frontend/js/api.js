import { API_BASE } from "./config.js";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers
    },
    ...options
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const message = data?.error?.message || data?.message || `Request failed: ${response.status}`;
    throw new Error(message);
  }

  return data;
}

function queryString(params = {}) {
  const query = new URLSearchParams();

  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== "") {
      query.set(key, value);
    }
  }

  const result = query.toString();
  return result ? `?${result}` : "";
}

export const api = {
  health() {
    return request("/health");
  },

  dashboard(month) {
    return request(`/api/dashboard${queryString({ month })}`);
  },

  getTransactions(filters = {}) {
    return request(`/api/transactions${queryString(filters)}`);
  },

  addTransaction(payload) {
    return request("/api/transactions", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },

  deleteTransaction(id) {
    return request(`/api/transactions/${encodeURIComponent(id)}`, {
      method: "DELETE"
    });
  },

  getBudget(month) {
    return request(`/api/budget${queryString({ month })}`);
  },

  saveBudget(payload) {
    return request("/api/budget", {
      method: "PUT",
      body: JSON.stringify(payload)
    });
  },

  suggestCategory(description) {
    return request("/api/ai/suggest-category", {
      method: "POST",
      body: JSON.stringify({ description })
    });
  },

  getDecisions() {
    return request("/api/decisions");
  },

  evaluatePurchase(payload) {
    return request("/api/decisions/evaluate", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  },

  updateDecision(id, decision) {
    return request(`/api/decisions/${encodeURIComponent(id)}`, {
      method: "PATCH",
      body: JSON.stringify({ decision })
    });
  },

  getSettings() {
    return request("/api/settings");
  },

  updateSettings(payload) {
    return request("/api/settings", {
      method: "PATCH",
      body: JSON.stringify(payload)
    });
  }
};
