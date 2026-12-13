import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { cancelBooking, myBookings } from "../api/bookings";
import {
  eventImage,
  formatDate,
  formatINR,
  hasEventStarted,
} from "../lib/format";

function BookingCard({ booking, onCancel, busy }) {
  const cancelled = booking.status === "cancelled";
  const started = hasEventStarted(booking.event.starts_at);
  const canCancel = !cancelled && !started;

  return (
    <article className="card flex flex-col gap-5 sm:flex-row sm:items-center">
      <img
        src={eventImage(booking.event)}
        alt={booking.event.name}
        className="h-32 w-full shrink-0 rounded-2xl object-cover sm:h-28 sm:w-44"
      />

      <div className="min-w-0 flex-1">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h3 className="font-display text-xl font-semibold text-ink">
                {booking.event.name}
              </h3>
              {booking.tier_name && (
                <span className="rounded-full border border-royal-400/30 bg-royal-500/20 px-2.5 py-0.5 text-xs font-semibold text-blue-300">
                  {booking.tier_name}
                </span>
              )}
            </div>
            <p className="mt-1 text-sm text-muted">{booking.event.venue}</p>
          </div>
          <span
            className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${
              cancelled
                ? "border border-white/10 bg-white/5 text-muted"
                : "border border-emerald-400/30 bg-emerald-500/15 text-emerald-300"
            }`}
          >
            {cancelled ? "Cancelled" : "Confirmed"}
          </span>
        </div>

        <dl className="mt-4 grid grid-cols-2 gap-y-3 text-sm sm:grid-cols-4">
          <div>
            <dt className="text-xs uppercase tracking-wider text-muted">When</dt>
            <dd className="mt-0.5 font-medium text-ink">
              {formatDate(booking.event.starts_at)}
            </dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wider text-muted">
              Tickets
            </dt>
            <dd className="mt-0.5 font-medium text-ink">{booking.tickets}</dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wider text-muted">
              Total paid
            </dt>
            <dd className="mt-0.5 font-semibold text-ink">
              {formatINR(booking.total_price)}
            </dd>
          </div>
          <div>
            <dt className="text-xs uppercase tracking-wider text-muted">
              Booked on
            </dt>
            <dd className="mt-0.5 font-medium text-ink">
              {formatDate(booking.booked_at)}
            </dd>
          </div>
        </dl>

        {!cancelled && (
          <div className="mt-4 flex items-center justify-end border-t border-white/10 pt-3">
            {canCancel ? (
              <button
                type="button"
                className="btn-ghost border-danger/30 px-5 py-2 text-rose-300 hover:bg-danger/15"
                onClick={() => onCancel(booking)}
                disabled={busy}
              >
                {busy ? "Cancelling…" : "Cancel booking"}
              </button>
            ) : (
              <span className="text-xs text-muted">
                Event has already started · Cancellation closed
              </span>
            )}
          </div>
        )}
      </div>
    </article>
  );
}

export default function MyBookings() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busyId, setBusyId] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setBookings(await myBookings());
    } catch (err) {
      setError(err.message);
      setBookings([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleCancel = async (booking) => {
    if (
      !window.confirm(
        `Cancel your booking for “${booking.event.name}”? This returns your seats.`,
      )
    ) {
      return;
    }
    setBusyId(booking.id);
    setError("");
    try {
      const updated = await cancelBooking(booking.id);
      setBookings((current) =>
        current.map((item) =>
          item.id === booking.id ? { ...item, ...updated } : item,
        ),
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setBusyId(null);
    }
  };

  const active = bookings.filter((booking) => booking.status !== "cancelled");
  const cancelled = bookings.filter((booking) => booking.status === "cancelled");

  return (
    <main className="mx-auto max-w-6xl px-4 py-10">
      <p className="text-xs font-semibold uppercase tracking-widest text-royal-400">
        Your passes
      </p>
      <h1 className="mt-1 font-display text-4xl font-bold tracking-tight text-ink">
        My Bookings
      </h1>
      <p className="mt-1.5 text-sm text-muted">
        Confirmed passes, ticket tiers, and instant seat-restoring cancellation.
      </p>

      {error && (
        <p className="mt-6 rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
          {error}
        </p>
      )}

      {loading ? (
        <p className="mt-8 text-muted">Loading bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="card mt-8 text-center">
          <p className="font-display text-xl font-semibold">No bookings yet</p>
          <p className="mt-2 text-sm text-muted">
            When you reserve tickets, your passes will appear here.
          </p>
          <Link to="/events" className="btn-primary mt-6 inline-flex">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="mt-8 space-y-8">
          <section>
            <h2 className="font-display text-2xl font-semibold text-ink">
              Active{" "}
              <span className="text-base font-medium text-muted">
                ({active.length})
              </span>
            </h2>
            {active.length === 0 ? (
              <p className="mt-3 text-sm text-muted">No active bookings.</p>
            ) : (
              <div className="mt-4 space-y-4">
                {active.map((booking) => (
                  <BookingCard
                    key={booking.id}
                    booking={booking}
                    onCancel={handleCancel}
                    busy={busyId === booking.id}
                  />
                ))}
              </div>
            )}
          </section>

          {cancelled.length > 0 && (
            <section>
              <h2 className="font-display text-2xl font-semibold text-ink">
                Cancelled{" "}
                <span className="text-base font-medium text-muted">
                  ({cancelled.length})
                </span>
              </h2>
              <div className="mt-4 space-y-4">
                {cancelled.map((booking) => (
                  <BookingCard
                    key={booking.id}
                    booking={booking}
                    onCancel={handleCancel}
                    busy={false}
                  />
                ))}
              </div>
            </section>
          )}
        </div>
      )}
    </main>
  );
}
