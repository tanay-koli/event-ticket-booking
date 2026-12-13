import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { listEvents } from "../api/events";
import BookingDialog from "../components/BookingDialog";
import EventCard from "../components/EventCard";
import { useAuth } from "../context/AuthContext";
import { CATEGORY_OPTIONS } from "../lib/format";

export default function Home() {
  const { isAuthenticated, user } = useAuth();
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(false);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    if (!isAuthenticated) {
      setEvents([]);
      return;
    }
    let active = true;
    setLoading(true);
    listEvents()
      .then((data) => {
        if (active) setEvents(data);
      })
      .catch(() => {
        if (active) setEvents([]);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [isAuthenticated]);

  return (
    <main className="pb-16">
      {/* Reticket-inspired full-bleed royal-blue gradient hero */}
      <section className="relative overflow-hidden border-b border-white/10 bg-gradient-to-b from-[#173BB8] via-[#102572] to-bg">
        <div className="pointer-events-none absolute -top-32 left-1/2 h-96 w-[760px] -translate-x-1/2 rounded-full bg-blue-400/20 blur-3xl" />

        <div className="relative mx-auto max-w-6xl px-4 py-14 sm:py-20">
          <span className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-1.5 text-xs font-semibold text-blue-100 backdrop-blur-sm">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            Live tier inventory · Instant seat lock · Zero overselling
          </span>

          <h1 className="mt-6 max-w-3xl font-display text-4xl font-bold leading-[1.05] tracking-tight text-white sm:text-6xl">
            Never miss the live moment again.
          </h1>
          <p className="mt-5 max-w-xl text-base text-blue-100/85 sm:text-lg">
            Discover concerts, tech summits, cricket &amp; football clashes, and
            stand-up theatre. Pick your exact tier on an interactive venue map
            and lock seats in seconds.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            {isAuthenticated ? (
              <>
                <Link
                  to="/events"
                  className="rounded-full bg-white px-6 py-3 text-sm font-bold text-[#102572] shadow-lg transition hover:bg-blue-50"
                >
                  Explore all events
                </Link>
                <Link to="/bookings" className="btn-ghost">
                  My Bookings
                </Link>
              </>
            ) : (
              <>
                <Link
                  to="/register"
                  className="rounded-full bg-white px-6 py-3 text-sm font-bold text-[#102572] shadow-lg transition hover:bg-blue-50"
                >
                  Create an account
                </Link>
                <Link to="/login" className="btn-ghost">
                  Log in
                </Link>
              </>
            )}
          </div>

          {isAuthenticated ? (
            <p className="mt-6 text-sm text-blue-100/75">
              Signed in as <span className="font-semibold text-white">{user?.name}</span>
              {user?.role === "admin" ? " (Admin)" : ""}.
            </p>
          ) : (
            <div className="mt-8 inline-flex flex-wrap items-center gap-x-6 gap-y-2 rounded-2xl border border-white/15 bg-black/30 px-4 py-3 text-xs text-blue-100/85 backdrop-blur">
              <span className="font-semibold text-white">Demo accounts:</span>
              <span>User: demo@example.com / demo-password</span>
              <span>Admin: admin@example.com / admin-password</span>
            </div>
          )}
        </div>
      </section>

      <div className="mx-auto max-w-6xl px-4">
        {/* Category pills */}
        <section className="mt-10">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h2 className="font-display text-2xl font-bold text-ink">
              Browse by category
            </h2>
            {isAuthenticated && (
              <Link
                to="/events"
                className="text-sm font-semibold text-royal-400 hover:text-blue-300"
              >
                Search &amp; filter all &rarr;
              </Link>
            )}
          </div>

          <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {CATEGORY_OPTIONS.map((cat) => (
              <button
                key={cat.value}
                type="button"
                onClick={() =>
                  navigate(
                    isAuthenticated
                      ? `/events?category=${cat.value}`
                      : "/login",
                  )
                }
                className="flex items-center justify-between rounded-2xl border border-white/10 bg-surface px-5 py-4 text-left transition hover:border-royal-500/50 hover:bg-surfaceElevated"
              >
                <div>
                  <p className="font-display text-lg font-semibold text-ink">
                    {cat.label}
                  </p>
                  <p className="text-xs text-muted">
                    {isAuthenticated ? "View upcoming" : "Log in to browse"}
                  </p>
                </div>
                <span className="text-royal-400">&rarr;</span>
              </button>
            ))}
          </div>
        </section>

        {/* Upcoming events dashboard when authenticated */}
        {isAuthenticated ? (
          <section className="mt-12">
            <div className="flex flex-wrap items-end justify-between gap-4">
              <div>
                <h2 className="font-display text-3xl font-bold text-ink">
                  Upcoming events
                </h2>
                <p className="mt-1 text-sm text-muted">
                  Live seat counts across every ticket tier.
                </p>
              </div>
              <Link to="/events" className="btn-ghost px-5 py-2.5">
                Filter &amp; search ({events.length})
              </Link>
            </div>

            {loading ? (
              <p className="mt-6 text-muted">Loading upcoming events…</p>
            ) : events.length === 0 ? (
              <div className="card mt-6 text-center">
                <p className="font-display text-xl font-semibold">
                  No upcoming events yet
                </p>
                <p className="mt-2 text-sm text-muted">
                  Admins can publish new events and tiers from the Admin console.
                </p>
              </div>
            ) : (
              <div className="mt-6 grid gap-6 md:grid-cols-2">
                {events.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    onBook={setSelected}
                  />
                ))}
              </div>
            )}
          </section>
        ) : (
          <section className="mt-12 grid gap-4 md:grid-cols-3">
            <div className="card">
              <p className="text-xs font-semibold uppercase tracking-wider text-royal-400">
                01 · Tiered seating
              </p>
              <h3 className="mt-2 font-display text-xl font-semibold">
                Pick your exact zone
              </h3>
              <p className="mt-2 text-sm text-muted">
                Compare GA, Seated, VIP, Fanpit, and Lounge tiers with live
                remaining seats and an interactive stage map.
              </p>
            </div>
            <div className="card">
              <p className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                02 · Zero overselling
              </p>
              <h3 className="mt-2 font-display text-xl font-semibold">
                Atomic seat protection
              </h3>
              <p className="mt-2 text-sm text-muted">
                Database-guarded seat reservations ensure concurrent checkouts
                never oversell a single ticket.
              </p>
            </div>
            <div className="card">
              <p className="text-xs font-semibold uppercase tracking-wider text-violet-400">
                03 · Flexible plans
              </p>
              <h3 className="mt-2 font-display text-xl font-semibold">
                Instant seat-restoring cancel
              </h3>
              <p className="mt-2 text-sm text-muted">
                Cancel confirmed bookings anytime before showtime and seats
                automatically return to that tier.
              </p>
            </div>
          </section>
        )}
      </div>

      {selected && (
        <BookingDialog
          event={selected}
          onClose={() => setSelected(null)}
          onBooked={() => {
            setSelected(null);
            navigate("/bookings");
          }}
        />
      )}
    </main>
  );
}
