import { useCallback, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";

import { listEvents, searchEvents } from "../api/events";
import BookingDialog from "../components/BookingDialog";
import EventCard from "../components/EventCard";
import { CATEGORY_OPTIONS } from "../lib/format";

const EMPTY_FILTERS = {
  q: "",
  venue: "",
  category: "",
  dateFrom: "",
  dateTo: "",
  minPrice: "",
  maxPrice: "",
};

export default function Events() {
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filtered, setFiltered] = useState(false);

  const loadUpcoming = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setEvents(await listEvents());
      setFiltered(false);
    } catch (err) {
      setError(err.message);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadUpcoming();
  }, [loadUpcoming]);

  const update = (key) => (event) =>
    setFilters((current) => ({ ...current, [key]: event.target.value }));

  const handleSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const hasFilters = Object.values(filters).some((value) => value !== "");
      if (hasFilters) {
        setEvents(await searchEvents(filters));
        setFiltered(true);
      } else {
        setEvents(await listEvents());
        setFiltered(false);
      }
    } catch (err) {
      setError(err.message);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setFilters(EMPTY_FILTERS);
    loadUpcoming();
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="font-display text-4xl font-semibold tracking-tight">
        Events
      </h1>
      <p className="mt-2 text-muted">
        Find something worth leaving the house for.
      </p>

      <form onSubmit={handleSubmit} className="card mt-8 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="sm:col-span-2">
            <label className="label" htmlFor="q">
              Search
            </label>
            <input
              id="q"
              type="text"
              className="input"
              placeholder="Event name, keyword…"
              value={filters.q}
              onChange={update("q")}
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label" htmlFor="venue">
              Venue
            </label>
            <input
              id="venue"
              type="text"
              className="input"
              placeholder="Any venue"
              value={filters.venue}
              onChange={update("venue")}
            />
          </div>
          <div>
            <label className="label" htmlFor="category">
              Category
            </label>
            <select
              id="category"
              className="input"
              value={filters.category}
              onChange={update("category")}
            >
              <option value="">All categories</option>
              {CATEGORY_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="label" htmlFor="dateFrom">
              From
            </label>
            <input
              id="dateFrom"
              type="date"
              className="input"
              value={filters.dateFrom}
              onChange={update("dateFrom")}
            />
          </div>
          <div>
            <label className="label" htmlFor="dateTo">
              To
            </label>
            <input
              id="dateTo"
              type="date"
              className="input"
              value={filters.dateTo}
              onChange={update("dateTo")}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label" htmlFor="minPrice">
                Min ₹
              </label>
              <input
                id="minPrice"
                type="number"
                min="0"
                className="input"
                value={filters.minPrice}
                onChange={update("minPrice")}
              />
            </div>
            <div>
              <label className="label" htmlFor="maxPrice">
                Max ₹
              </label>
              <input
                id="maxPrice"
                type="number"
                min="0"
                className="input"
                value={filters.maxPrice}
                onChange={update("maxPrice")}
              />
            </div>
          </div>
        </div>

        <div className="flex flex-wrap gap-3">
          <button type="submit" className="btn-primary" disabled={loading}>
            Search events
          </button>
          <button
            type="button"
            className="btn-ghost"
            onClick={handleReset}
            disabled={loading}
          >
            Reset
          </button>
        </div>
      </form>

      {error && (
        <p className="mt-6 rounded-2xl bg-danger/10 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}

      <div className="mt-8">
        {loading ? (
          <p className="text-muted">Loading events…</p>
        ) : events.length === 0 ? (
          <div className="card text-center">
            <p className="font-display text-xl font-semibold">
              {filtered ? "No events match your search" : "No upcoming events"}
            </p>
            <p className="mt-2 text-sm text-muted">
              {filtered
                ? "Try widening your filters."
                : "Check back soon for new events."}
            </p>
          </div>
        ) : (
          <>
            <p className="mb-4 text-sm text-muted">
              {events.length} event{events.length === 1 ? "" : "s"}
              {filtered ? " found" : " upcoming"}
            </p>
            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {events.map((event) => (
                <EventCard key={event.id} event={event} onBook={setSelected} />
              ))}
            </div>
          </>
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
