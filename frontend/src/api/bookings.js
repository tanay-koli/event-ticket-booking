import { apiFetch } from "./client";

export function bookEvent(eventId, tickets) {
  return apiFetch(`/api/events/${eventId}/book`, {
    method: "POST",
    body: { tickets },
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
