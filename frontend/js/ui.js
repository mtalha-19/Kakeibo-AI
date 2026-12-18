
export function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => {
    const entities = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;"
    };

    return entities[char];
  });
}

export function formatMoney(value, currency = "PKR") {
  const amount = Number(value) || 0;

  return new Intl.NumberFormat("en-PK", {
    style: "currency",
    currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  }).format(amount);
}

export function formatPct(value) {
  const percentage = Number(value) || 0;
  return `${percentage.toFixed(1)}%`;
}

export function notify(message) {
  let toast = document.querySelector(".toast");

  if (!toast) {
    toast = document.createElement("div");
    toast.className = "toast";
    toast.setAttribute("role", "status");
    document.body.appendChild(toast);
  }

  toast.textContent = message;
  toast.hidden = false;

  if (toast.hideTimer) {
    clearTimeout(toast.hideTimer);
  }

  toast.hideTimer = setTimeout(() => {
    toast.hidden = true;
  }, 3000);
}
