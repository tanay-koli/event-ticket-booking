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
  EVENT_IMAGE_PRESETS,
  ZONE_OPTIONS,
  categoryLabel,
  eventImage,
  formatDate,
  formatINR,
} from "../lib/format";

const DEFAULT_TIERS = [
  {
    name: "GA",
    zone: "ga",
    description: "General floor · Standing",
    price: "1499",
    totalSeats: "120",
  },
  {
    name: "VIP",
    zone: "vip",
    description: "Elevated deck · Express entry",
    price: "2999",
    totalSeats: "40",
  },
  {
    name: "Fanpit",
    zone: "fanpit",
    description: "Closest to stage · Standing pit",
    price: "4999",
    totalSeats: "15",
  },
];

const EMPTY_CREATE = {
  code: "",
  name: "",
  venue: "",
  category: "concert",
  startsAt: "",
  imageUrl: EVENT_IMAGE_PRESETS[0].url,
  tiers: DEFAULT_TIERS,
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

  const updateTier = (index, key) => (event) =>
    setForm((current) => ({
      ...current,
      tiers: current.tiers.map((tier, idx) =>
        idx === index ? { ...tier, [key]: event.target.value } : tier,
      ),
    }));

  const addTierRow = () =>
    setForm((current) => ({
      ...current,
      tiers: [
        ...current.tiers,
        {
          name: "",
          zone: "seated",
          description: "",
          price: "1999",
          totalSeats: "25",
        },
      ],
    }));

  const removeTierRow = (index) =>
    setForm((current) => ({
      ...current,
      tiers: current.tiers.filter((_, idx) => idx !== index),
    }));

  const handleSubmit = async (submitEvent) => {
    submitEvent.preventDefault();
    setError("");
    setBusy(true);
    try {
      const tiersPayload = form.tiers.map((tier, index) => ({
        ...(tier.id ? { id: tier.id } : {}),
        name: tier.name.trim(),
        zone: tier.zone,
        description: tier.description.trim(),
        price: Math.round(Number(tier.price) * 100),
        total_seats: Number(tier.totalSeats),
        sort_order: index,
      }));

      const payload = {
        code: form.code.trim(),
        name: form.name.trim(),
        venue: form.venue.trim(),
        category: form.category,
        starts_at: new Date(form.startsAt).toISOString(),
        image_url: form.imageUrl.trim() || null,
        tiers: tiersPayload,
      };
      if (tiersPayload.length === 0) {
        payload.ticket_price = Math.round(Number(form.price || 0) * 100);
        if (mode === "create") {
          payload.total_seats = Number(form.totalSeats || 0);
        }
      }
      await onDone(payload);
      if (mode === "create") {
        setForm(EMPTY_CREATE);
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} className="card space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="font-display text-2xl font-bold text-ink">
          {mode === "create" ? "Create event" : "Edit event"}
        </h2>
        <span className="text-xs text-muted">
          Event starting price &amp; total seats auto-sync from tiers
        </span>
      </div>

      {error && (
        <p className="rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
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
            placeholder="SUNBURN-26"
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
            placeholder="Sunburn Arena ft. DJ Snake"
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
            placeholder="Terraform Arena, Bengaluru"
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
          <label className="label" htmlFor="event-image">
            Cover image URL
          </label>
          <input
            id="event-image"
            type="text"
            maxLength={512}
            className="input"
            placeholder="/images/events/concert-edm.jpg"
            value={form.imageUrl}
            onChange={update("imageUrl")}
          />
        </div>
      </div>

      {/* Image presets + preview */}
      <div className="flex flex-wrap items-center gap-3 rounded-2xl border border-white/10 bg-surfaceElevated p-3">
        <img
          src={form.imageUrl || EVENT_IMAGE_PRESETS[0].url}
          alt="Cover preview"
          className="h-14 w-24 rounded-xl object-cover ring-1 ring-white/15"
        />
        <div className="flex flex-1 flex-wrap gap-1.5">
          {EVENT_IMAGE_PRESETS.map((preset) => (
            <button
              key={preset.url}
              type="button"
              onClick={() =>
                setForm((current) => ({ ...current, imageUrl: preset.url }))
              }
              className={`rounded-full px-3 py-1 text-xs font-medium transition ${
                form.imageUrl === preset.url
                  ? "bg-royal-500 text-white"
                  : "border border-white/10 bg-white/5 text-muted hover:text-ink"
              }`}
            >
              {preset.label}
            </button>
          ))}
        </div>
      </div>

      {/* Ticket Tiers */}
      <div className="space-y-3 border-t border-white/10 pt-5">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="font-display text-lg font-semibold text-ink">
              Ticket tiers
            </h3>
            <p className="text-xs text-muted">
              Define each tier&apos;s zone, price (₹), and seat capacity.
            </p>
          </div>
          <button
            type="button"
            className="btn-ghost px-4 py-2 text-xs"
            onClick={addTierRow}
          >
            + Add tier
          </button>
        </div>

        <div className="space-y-3">
          {form.tiers.map((tier, index) => (
            <div
              key={tier.id ?? `new-${index}`}
              className="grid gap-3 rounded-2xl border border-white/10 bg-surfaceElevated p-3.5 sm:grid-cols-12"
            >
              <div className="sm:col-span-3">
                <label className="label">Tier name</label>
                <input
                  type="text"
                  required
                  maxLength={80}
                  className="input py-2"
                  placeholder="VIP"
                  value={tier.name}
                  onChange={updateTier(index, "name")}
                />
              </div>
              <div className="sm:col-span-2">
                <label className="label">Zone</label>
                <select
                  className="input py-2"
                  value={tier.zone}
                  onChange={updateTier(index, "zone")}
                >
                  {ZONE_OPTIONS.map((z) => (
                    <option key={z.value} value={z.value}>
                      {z.label}
                    </option>
                  ))}
                </select>
              </div>
              <div className="sm:col-span-3">
                <label className="label">Perks / Notes</label>
                <input
                  type="text"
                  maxLength={255}
                  className="input py-2"
                  placeholder="Elevated deck · Standing"
                  value={tier.description}
                  onChange={updateTier(index, "description")}
                />
              </div>
              <div className="sm:col-span-2">
                <label className="label">Price (₹)</label>
                <input
                  type="number"
                  min="0"
                  step="1"
                  required
                  className="input py-2"
                  value={tier.price}
                  onChange={updateTier(index, "price")}
                />
              </div>
              <div className="flex items-end gap-2 sm:col-span-2">
                <div className="flex-1">
                  <label className="label">Seats</label>
                  <input
                    type="number"
                    min="0"
                    step="1"
                    required
                    className="input py-2"
                    value={tier.totalSeats}
                    onChange={updateTier(index, "totalSeats")}
                  />
                </div>
                {form.tiers.length > 1 && (
                  <button
                    type="button"
                    onClick={() => removeTierRow(index)}
                    className="rounded-xl border border-white/10 px-2.5 py-2 text-xs text-rose-300 hover:bg-danger/15"
                    aria-label="Remove tier"
                  >
                    &times;
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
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

function SeatAdder({ event, onAdd }) {
  const tiers = event.tiers ?? [];
  const [tierId, setTierId] = useState(tiers[0]?.id ? String(tiers[0].id) : "");
  const [value, setValue] = useState("10");
  const [busy, setBusy] = useState(false);

  const handleAdd = async () => {
    const seats = Number(value);
    if (!Number.isInteger(seats) || seats < 1) return;
    setBusy(true);
    try {
      await onAdd(event.id, seats, tierId ? Number(tierId) : null);
      setValue("10");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex flex-wrap items-center gap-2">
      {tiers.length > 0 && (
        <select
          className="input w-36 py-2 text-xs"
          value={tierId}
          onChange={(e) => setTierId(e.target.value)}
          aria-label="Select tier for adding seats"
        >
          {tiers.map((tier) => (
            <option key={tier.id} value={tier.id}>
              {tier.name} ({tier.seats_available} left)
            </option>
          ))}
        </select>
      )}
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
        className="btn-ghost px-4 py-2 text-xs"
        onClick={handleAdd}
        disabled={busy}
      >
        {busy ? "Adding…" : "+ Add seats"}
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
    setNotice("Event created with ticket tiers.");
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

  const handleAddSeats = async (eventId, seats, tierId) => {
    setError("");
    setNotice("");
    try {
      const updated = await addSeats(eventId, seats, tierId);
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
      <p className="text-xs font-semibold uppercase tracking-widest text-royal-400">
        Organizer console
      </p>
      <h1 className="mt-1 font-display text-4xl font-bold tracking-tight text-ink">
        Admin
      </h1>
      <p className="mt-1.5 text-sm text-muted">
        Publish events, configure ticket tiers, and manage per-tier seat inventory.
      </p>

      {error && (
        <p className="mt-6 rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
          {error}
        </p>
      )}
      {notice && (
        <p className="mt-6 rounded-2xl border border-emerald-400/30 bg-emerald-500/15 px-4 py-3 text-sm text-emerald-200">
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
              imageUrl: editing.image_url ?? "",
              price: String(editing.ticket_price / 100),
              totalSeats: String(editing.total_seats),
              tiers: (editing.tiers ?? []).map((t) => ({
                id: t.id,
                name: t.name,
                zone: t.zone,
                description: t.description ?? "",
                price: String(t.price / 100),
                totalSeats: String(t.total_seats),
              })),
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
        <h2 className="font-display text-2xl font-bold text-ink">
          Upcoming events ({events.length})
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
                  <div className="flex min-w-0 flex-1 items-start gap-4">
                    <img
                      src={eventImage(event)}
                      alt={event.name}
                      className="hidden h-20 w-32 shrink-0 rounded-2xl object-cover sm:block"
                    />
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <h3 className="font-display text-xl font-semibold text-ink">
                          {event.name}
                        </h3>
                        <span className="rounded-full bg-royal-500/20 px-3 py-0.5 text-xs font-semibold text-blue-300">
                          {categoryLabel(event.category)}
                        </span>
                      </div>
                      <p className="mt-1 text-sm text-muted">
                        {event.code} · {event.venue}
                      </p>
                      <p className="mt-1 text-sm text-ink/80">
                        {formatDate(event.starts_at)} · From{" "}
                        {formatINR(event.ticket_price)} ·{" "}
                        <span className="font-semibold">
                          {event.seats_available} / {event.total_seats}
                        </span>{" "}
                        seats left
                      </p>

                      {(event.tiers ?? []).length > 0 && (
                        <div className="mt-2.5 flex flex-wrap gap-1.5">
                          {event.tiers.map((tier) => (
                            <span
                              key={tier.id}
                              className="rounded-xl border border-white/10 bg-surfaceElevated px-2.5 py-1 text-xs text-ink/85"
                            >
                              {tier.name}: {formatINR(tier.price)} (
                              {tier.seats_available}/{tier.total_seats} left)
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2.5">
                    <SeatAdder event={event} onAdd={handleAddSeats} />
                    <button
                      type="button"
                      className="btn-ghost px-4 py-2 text-xs"
                      onClick={() => startEdit(event)}
                    >
                      Edit
                    </button>
                    <button
                      type="button"
                      className="btn-ghost border-danger/30 px-4 py-2 text-xs text-rose-300 hover:bg-danger/15"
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
