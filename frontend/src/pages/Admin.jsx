import { useCallback, useEffect, useState } from "react";

import {
  addSeats,
  createEvent,
  deleteEvent,
  updateEvent,
} from "../api/admin";
import { listEvents } from "../api/events";
import {
  CATEGORY_OPTIONS,
  categoryLabel,
  formatDate,
  formatINR,
} from "../lib/format";

const EMPTY_CREATE = {
  code: "",
  name: "",
  venue: "",
  category: "concert",
  startsAt: "",
  price: "",
  totalSeats: "",
};

function toLocalInput(iso) {
  const date = new Date(iso);
  const pad = (value) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function EventForm({ mode, initial, onDone, onCancel }) {
  const [form, setForm] = useState(initial);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const update = (key) => (event) =>
    setForm((current) => ({ ...current, [key]: event.target.value }));

  const handleSubmit = async (submitEvent) => {
    submitEvent.preventDefault();
    setError("");
    setBusy(true);
    try {
      const payload = {
        code: form.code.trim(),
        name: form.name.trim(),
        venue: form.venue.trim(),
        category: form.category,
        starts_at: new Date(form.startsAt).toISOString(),
        ticket_price: Math.round(Number(form.price) * 100),
      };
      if (mode === "create") {
        payload.total_seats = Number(form.totalSeats);
      }
      await onDone(payload);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="card space-y-4">
      <h2 className="font-display text-2xl font-semibold">
        {mode === "create" ? "Create event" : "Edit event"}
      </h2>

      {error && (
        <p className="rounded-2xl bg-danger/10 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label className="label" htmlFor="event-code">
            Code
          </label>
          <input
            id="event-code"
            type="text"
            required
            maxLength={64}
            className="input"
            value={form.code}
            onChange={update("code")}
          />
        </div>
        <div>
          <label className="label" htmlFor="event-name">
            Name
          </label>
          <input
            id="event-name"
            type="text"
            required
            maxLength={255}
            className="input"
            value={form.name}
            onChange={update("name")}
          />
        </div>
        <div>
          <label className="label" htmlFor="event-venue">
            Venue
          </label>
          <input
            id="event-venue"
            type="text"
            required
            maxLength={255}
            className="input"
            value={form.venue}
            onChange={update("venue")}
          />
        </div>
        <div>
          <label className="label" htmlFor="event-category">
            Category
          </label>
          <select
            id="event-category"
            className="input"
            value={form.category}
            onChange={update("category")}
          >
            {CATEGORY_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label className="label" htmlFor="event-starts">
            Starts at
          </label>
          <input
            id="event-starts"
            type="datetime-local"
            required
            className="input"
            value={form.startsAt}
            onChange={update("startsAt")}
          />
        </div>
        <div>
          <label className="label" htmlFor="event-price">
            Ticket price (₹)
          </label>
          <input
            id="event-price"
            type="number"
            min="0"
            step="1"
            required
            className="input"
            value={form.price}
            onChange={update("price")}
          />
        </div>
        {mode === "create" && (
          <div>
            <label className="label" htmlFor="event-seats">
              Total seats
            </label>
            <input
              id="event-seats"
              type="number"
              min="0"
              step="1"
              required
              className="input"
              value={form.totalSeats}
              onChange={update("totalSeats")}
            />
          </div>
        )}
      </div>

      <div className="flex flex-wrap gap-3">
        <button type="submit" className="btn-primary" disabled={busy}>
          {busy
            ? "Saving…"
            : mode === "create"
              ? "Create event"
              : "Save changes"}
        </button>
        {onCancel && (
          <button
            type="button"
            className="btn-ghost"
            onClick={onCancel}
            disabled={busy}
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}

function SeatAdder({ eventId, onAdd }) {
  const [value, setValue] = useState("1");
  const [busy, setBusy] = useState(false);

  const handleAdd = async () => {
    const seats = Number(value);
    if (!Number.isInteger(seats) || seats < 1) return;
    setBusy(true);
    try {
      await onAdd(eventId, seats);
      setValue("1");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex items-center gap-2">
      <input
        type="number"
        min="1"
        step="1"
        className="input w-20 py-2 text-center"
        value={value}
        onChange={(event) => setValue(event.target.value)}
        aria-label="Seats to add"
      />
      <button
        type="button"
        className="btn-ghost px-4 py-2"
        onClick={handleAdd}
        disabled={busy}
      >
        {busy ? "Adding…" : "Add seats"}
      </button>
    </div>
  );
}

export default function Admin() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [editing, setEditing] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setEvents(await listEvents());
    } catch (err) {
      setError(err.message);
      setEvents([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const handleCreate = async (payload) => {
    await createEvent(payload);
    await load();
    setNotice("Event created.");
  };

  const handleUpdate = async (payload) => {
    await updateEvent(editing.id, payload);
    setEditing(null);
    await load();
    setNotice("Event updated.");
  };

  const handleDelete = async (event) => {
    if (!window.confirm(`Delete “${event.name}”? This cannot be undone.`)) {
      return;
    }
    setError("");
    setNotice("");
    try {
      await deleteEvent(event.id);
      await load();
      setNotice("Event deleted.");
    } catch (err) {
      setError(err.message);
    }
  };

  const handleAddSeats = async (eventId, seats) => {
    setError("");
    setNotice("");
    try {
      const updated = await addSeats(eventId, seats);
      setEvents((current) =>
        current.map((event) => (event.id === eventId ? updated : event)),
      );
      setNotice(`Added ${seats} seat${seats === 1 ? "" : "s"}.`);
    } catch (err) {
      setError(err.message);
    }
  };

  const startEdit = (event) => {
    setEditing(event);
    setError("");
    setNotice("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  return (
    <main className="mx-auto max-w-6xl px-4 py-10">
      <h1 className="font-display text-4xl font-semibold tracking-tight">
        Admin
      </h1>
      <p className="mt-2 text-muted">
        Create events, adjust seat inventory, and keep the listings tidy.
      </p>

      {error && (
        <p className="mt-6 rounded-2xl bg-danger/10 px-4 py-3 text-sm text-danger">
          {error}
        </p>
      )}
      {notice && (
        <p className="mt-6 rounded-2xl bg-emerald-100 px-4 py-3 text-sm text-emerald-800">
          {notice}
        </p>
      )}

      <div className="mt-8">
        {editing ? (
          <EventForm
            key={editing.id}
            mode="edit"
            initial={{
              code: editing.code,
              name: editing.name,
              venue: editing.venue,
              category: editing.category,
              startsAt: toLocalInput(editing.starts_at),
              price: String(editing.ticket_price / 100),
              totalSeats: String(editing.total_seats),
            }}
            onDone={handleUpdate}
            onCancel={() => setEditing(null)}
          />
        ) : (
          <EventForm
            mode="create"
            initial={EMPTY_CREATE}
            onDone={handleCreate}
          />
        )}
      </div>

      <section className="mt-10">
        <h2 className="font-display text-2xl font-semibold">
          Upcoming events
        </h2>

        {loading ? (
          <p className="mt-4 text-muted">Loading events…</p>
        ) : events.length === 0 ? (
          <p className="mt-4 text-sm text-muted">
            No upcoming events yet. Create one above.
          </p>
        ) : (
          <div className="mt-4 space-y-4">
            {events.map((event) => (
              <article key={event.id} className="card">
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="font-display text-xl font-semibold">
                        {event.name}
                      </h3>
                      <span className="rounded-full bg-lavender-100 px-3 py-0.5 text-xs font-semibold text-lavender-600">
                        {categoryLabel(event.category)}
                      </span>
                    </div>
                    <p className="mt-1 text-sm text-muted">
                      {event.code} · {event.venue}
                    </p>
                    <p className="mt-1 text-sm text-ink/70">
                      {formatDate(event.starts_at)} · {formatINR(event.ticket_price)}
                    </p>
                    <p className="mt-1 text-sm text-muted">
                      {event.seats_available} of {event.total_seats} seats available
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-3">
                    <SeatAdder eventId={event.id} onAdd={handleAddSeats} />
                    <button
                      type="button"
                      className="btn-ghost px-4 py-2"
                      onClick={() => startEdit(event)}
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      className="btn-ghost px-4 py-2 text-danger"
                      onClick={() => handleDelete(event)}
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}
