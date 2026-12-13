import { apiFetch } from "./client";

export function listEvents() {
  return apiFetch("/api/events");
}

function toPaise(rupees) {
  if (rupees === "" || rupees === null || rupees === undefined) return null;
  const value = Number(rupees);
  if (Number.isNaN(value)) return null;
  return Math.round(value * 100);
}

export function searchEvents(filters = {}) {
  const { q, venue, category, dateFrom, dateTo, minPrice, maxPrice } = filters;
  const params = new URLSearchParams();

  if (q && q.trim()) params.set("q", q.trim());
  if (venue && venue.trim()) params.set("venue", venue.trim());
  if (category) params.set("category", category);
  if (dateFrom) params.set("date_from", new Date(`${dateFrom}T00:00:00`).toISOString());
  if (dateTo) params.set("date_to", new Date(`${dateTo}T23:59:59.999`).toISOString());

  const min = toPaise(minPrice);
  const max = toPaise(maxPrice);
  if (min !== null) params.set("min_price", String(min));
  if (max !== null) params.set("max_price", String(max));

  const query = params.toString();
  return apiFetch(`/api/events/search${query ? `?${query}` : ""}`);
}
