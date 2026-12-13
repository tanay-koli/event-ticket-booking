import { useCallback, useEffect, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";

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
  const [searchParams, setSearchParams] = useSearchParams();
  const initialCategory = searchParams.get("category") ?? "";

  const [events, setEvents] = useState([]);
  const [selected, setSelected] = useState(null);
  const [filters, setFilters] = useState({
    ...EMPTY_FILTERS,
    category: initialCategory,
  });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filtered, setFiltered] = useState(Boolean(initialCategory));

  const runLoad = useCallback(async (activeFilters) => {
    setLoading(true);
    setError("");
    try {
      const hasFilters = Object.values(activeFilters).some((v) => v !== "");
      if (hasFilters) {
        setEvents(await searchEvents(activeFilters));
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
  }, []);

  useEffect(() => {
    const urlCategory = searchParams.get("category") ?? "";
    const next = { ...EMPTY_FILTERS, category: urlCategory };
    setFilters(next);
    runLoad(next);
  }, [searchParams, runLoad]);

  const update = (key) => (event) =>
    setFilters((current) => ({ ...current, [key]: event.target.value }));

  const handleCategoryPill = (categoryValue) => {
    const next = { ...filters, category: categoryValue };
    setFilters(next);
    if (categoryValue) {
      setSearchParams({ category: categoryValue });
    } else {
      setSearchParams({});
    }
    runLoad(next);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    runLoad(filters);
  };

  const handleReset = () => {
    setFilters(EMPTY_FILTERS);
    setSearchParams({});
    runLoad(EMPTY_FILTERS);
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-10">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-widest text-royal-400">
            Live box office
          </p>
          <h1 className="mt-1 font-display text-4xl font-bold tracking-tight text-ink">
            All events
          </h1>
          <p className="mt-1.5 text-sm text-muted">
            Search by keyword, city/venue, category, date range, or ticket price.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => handleCategoryPill("")}
            className={`rounded-full px-4 py-2 text-xs font-semibold transition ${
              filters.category === ""
                ? "bg-royal-500 text-white"
                : "border border-white/10 bg-surface text-muted hover:text-ink"
            }`}
          >
            All
          </button>
          {CATEGORY_OPTIONS.map((option) => (
            <button
              key={option.value}
              type="button"
              onClick={() => handleCategoryPill(option.value)}
              className={`rounded-full px-4 py-2 text-xs font-semibold transition ${
                filters.category === option.value
                  ? "bg-royal-500 text-white"
                  : "border border-white/10 bg-surface text-muted hover:text-ink"
              }`}
            >
              {option.label}
            </button>
          ))}
        </div>
      </div>

      <form onSubmit={handleSubmit} className="card mt-7 space-y-4">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="sm:col-span-2">
            <label className="label" htmlFor="q">
              Search
            </label>
            <input
              id="q"
              type="text"
              className="input"
              placeholder="Artist, summit, match or show…"
              value={filters.q}
              onChange={update("q")}
            />
          </div>
          <div className="sm:col-span-2">
            <label className="label" htmlFor="venue">
              Venue / City
            </label>
            <input
              id="venue"
              type="text"
              className="input"
              placeholder="Bengaluru, Mumbai, Delhi…"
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
        <p className="mt-6 rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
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
              {filtered ? " matched" : " upcoming"}
            </p>
            <div className="grid gap-6 md:grid-cols-2">
              {events.map((event) => (
                <EventCard
                  key={event.id}
                  event={event}
                  onBook={setSelected}
                />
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
