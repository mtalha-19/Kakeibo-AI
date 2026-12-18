const params = new URLSearchParams(window.location.search);
export const USE_MOCK = params.get("mock") !== "0";
export const API_BASE = "";
export const CURRENCY = "PKR";
