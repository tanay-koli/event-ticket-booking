import { apiFetch } from "./client";

export function createEvent(payload) {
  return apiFetch("/api/events", { method: "POST", body: payload });
}

export function updateEvent(eventId, payload) {
  return apiFetch(`/api/events/${eventId}`, { method: "PUT", body: payload });
}

export function deleteEvent(eventId) {
  return apiFetch(`/api/events/${eventId}`, { method: "DELETE" });
}

export function addSeats(eventId, seats) {
  return apiFetch(`/api/events/${eventId}/add-seats`, {
    method: "POST",
    body: { seats },
  });
}
