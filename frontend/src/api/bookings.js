import { apiFetch } from "./client";

export function bookEvent(eventId, tickets, tierId = null) {
  const body = tierId ? { tickets, tier_id: tierId } : { tickets };
  return apiFetch(`/api/events/${eventId}/book`, {
    method: "POST",
    body,
  });
}

export function myBookings() {
  return apiFetch("/api/bookings/me");
}

export function cancelBooking(bookingId) {
  return apiFetch(`/api/bookings/${bookingId}/cancel`, {
    method: "POST",
  });
}
