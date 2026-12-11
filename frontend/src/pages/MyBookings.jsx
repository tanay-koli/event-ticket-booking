import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { cancelBooking, myBookings } from "../api/bookings";
import { formatDate, formatINR } from "../lib/format";

function BookingCard({ booking, onCancel, busy }) {
  const cancelled = booking.status === "cancelled";

  return (
    <article className="card">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-display text-xl font-semibold">
            {booking.event.name}
          </h3>
          <p className="mt-1 text-sm text-muted">{booking.event.venue}</p>
        </div>
        <span
          className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${
            cancelled
              ? "bg-ink/5 text-muted"
              : "bg-emerald-100 text-emerald-700"
          }`}
        >
          {cancelled ? "Cancelled" : "Confirmed"}
        </span>
      </div>

      <dl className="mt-4 grid grid-cols-2 gap-y-3 text-sm sm:grid-cols-4">
        <div>
          <dt className="text-muted">When</dt>
          <dd className="mt-0.5 font-medium">{formatDate(booking.event.starts_at)}</dd>
        </div>
        <div>
          <dt className="text-muted">Tickets</dt>
          <dd className="mt-0.5 font-medium">{booking.tickets}</dd>
        </div>
        <div>
          <dt className="text-muted">Total</dt>
          <dd className="mt-0.5 font-medium">{formatINR(booking.total_price)}</dd>
        </div>
        <div>
          <dt className="text-muted">Booked</dt>
          <dd className="mt-0.5 font-medium">{formatDate(booking.booked_at)}</dd>
        </div>
      </dl>

      {!cancelled && (
        <div className="mt-5 flex justify-end">
          <button
            type="button"
            className="btn-ghost px-5 py-2 text-danger"
            onClick={() => onCancel(booking)}
            disabled={busy}
          >
            {busy ? "Cancelling…" : "Cancel booking"}
          </button>
        </div>
      )}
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
        `Cancel your booking for “${booking.event.name}”? This frees your seats.`,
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
      <h1 className="font-display text-4xl font-semibold tracking-tight">
        My Bookings
      </h1>
      <p className="mt-2 text-muted">
        Everything you&apos;ve reserved, in one place.
      </p>

      {error && (
        <p className="mt-6 rounded-2xl bg-danger/10 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}

      {loading ? (
        <p className="mt-8 text-muted">Loading bookings…</p>
      ) : bookings.length === 0 ? (
        <div className="card mt-8 text-center">
          <p className="font-display text-xl font-semibold">No bookings yet</p>
          <p className="mt-2 text-sm text-muted">
            When you book an event, it&apos;ll show up here.
          </p>
          <Link to="/events" className="btn-primary mt-6 inline-flex">
            Browse events
          </Link>
        </div>
      ) : (
        <div className="mt-8 space-y-8">
          <section>
            <h2 className="font-display text-2xl font-semibold">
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
              <h2 className="font-display text-2xl font-semibold">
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
