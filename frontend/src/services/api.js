const BASE = import.meta.env.VITE_API_URL || "/api/v1";

async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "API error");
  }
  return res.json();
}

export const getCurrentForecast = (city) =>
  apiFetch(`/forecast/current/${encodeURIComponent(city)}`);

export const getSevenDayForecast = (city) =>
  apiFetch(`/forecast/7day/${encodeURIComponent(city)}`);

export const getAlerts = (city) =>
  apiFetch(`/alerts/${encodeURIComponent(city)}`).catch(() => ({ alerts: [] }));

export const getHistory = (city, days = 30) =>
  apiFetch(`/history/${encodeURIComponent(city)}?days=${days}`);

export const dismissAlert = (city) =>
  apiFetch(`/alerts/check/${encodeURIComponent(city)}`, { method: "POST" });
