import { useEffect, useState } from "react";

import { bookEvent } from "../api/bookings";
import { formatDate, formatINR } from "../lib/format";

export default function BookingDialog({ event, onClose, onBooked }) {
  const max = event.seats_available;
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    const onKey = (keyEvent) => {
      if (keyEvent.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const clamp = (value) => Math.min(max, Math.max(1, value));
  const total = tickets * event.ticket_price;

  const handleSubmit = async (submitEvent) => {
    submitEvent.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await bookEvent(event.id, tickets);
      onBooked();
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-ink/40 p-4"
      role="dialog"
      aria-modal="true"
      aria-label="Book tickets"
    >
      <div className="card w-full max-w-md">
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="font-display text-2xl font-semibold">Book tickets</h2>
            <p className="mt-1 text-sm text-muted">{event.name}</p>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-full px-2 text-2xl leading-none text-muted transition hover:text-ink"
            aria-label="Close"
          >
            &times;
          </button>
        </div>

        <div className="mt-4 space-y-1 text-sm text-ink/70">
          <p>{event.venue}</p>
          <p>{formatDate(event.starts_at)}</p>
          <p>
            {formatINR(event.ticket_price)} per ticket &middot; {max} seats left
          </p>
        </div>

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          {error && (
            <p className="rounded-2xl bg-danger/10 px-4 py-3 text-sm text-danger">
              {error}
            </p>
          )}

          <div>
            <span className="label">Tickets</span>
            <div className="flex items-center gap-3">
              <button
                type="button"
                className="btn-ghost h-10 w-10 !px-0 text-lg"
                onClick={() => setTickets((value) => clamp(value - 1))}
                disabled={tickets <= 1}
                aria-label="Fewer tickets"
              >
                &minus;
              </button>
              <input
                type="number"
                min="1"
                max={max}
                className="input w-24 text-center"
                value={tickets}
                onChange={(event) =>
                  setTickets(clamp(Number(event.target.value) || 1))
                }
              />
              <button
                type="button"
                className="btn-ghost h-10 w-10 !px-0 text-lg"
                onClick={() => setTickets((value) => clamp(value + 1))}
                disabled={tickets >= max}
                aria-label="More tickets"
              >
                +
              </button>
            </div>
          </div>

          <div className="flex items-center justify-between border-t border-ink/5 pt-4">
            <span className="text-sm text-muted">Total</span>
            <span className="text-xl font-semibold">{formatINR(total)}</span>
          </div>

          <div className="flex gap-3">
            <button
              type="button"
              className="btn-ghost flex-1"
              onClick={onClose}
              disabled={submitting}
            >
              Cancel
            </button>
            <button type="submit" className="btn-primary flex-1" disabled={submitting}>
              {submitting ? "Booking…" : "Confirm booking"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
