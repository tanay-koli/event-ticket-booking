import { useEffect, useMemo, useState } from "react";

import { bookEvent } from "../api/bookings";
import {
  ZONE_META,
  eventImage,
  formatDate,
  formatINR,
  getTierBadge,
} from "../lib/format";
import VenueMap from "./VenueMap";

export default function BookingDialog({ event, onClose, onBooked }) {
  const tiers = useMemo(() => event.tiers ?? [], [event.tiers]);
  const hasTiers = tiers.length > 0;

  const firstAvailableTier = useMemo(() => {
    if (!hasTiers) return null;
    return tiers.find((t) => t.seats_available > 0) ?? tiers[0];
  }, [hasTiers, tiers]);

  const [selectedTierId, setSelectedTierId] = useState(
    firstAvailableTier?.id ?? null,
  );
  const [sortBy, setSortBy] = useState("price");
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const selectedTier = useMemo(
    () => tiers.find((t) => t.id === selectedTierId) ?? null,
    [tiers, selectedTierId],
  );

  const sortedTiers = useMemo(() => {
    const copy = [...tiers];
    if (sortBy === "stage") {
      copy.sort((a, b) => {
        const ra = ZONE_META[a.zone]?.rank ?? 9;
        const rb = ZONE_META[b.zone]?.rank ?? 9;
        return ra - rb || a.price - b.price;
      });
    } else {
      copy.sort((a, b) => a.price - b.price || a.sort_order - b.sort_order);
    }
    return copy;
  }, [tiers, sortBy]);

  const maxSeats = selectedTier
    ? selectedTier.seats_available
    : event.seats_available;
  const unitPrice = selectedTier ? selectedTier.price : event.ticket_price;

  useEffect(() => {
    setTickets((prev) => Math.max(1, Math.min(maxSeats || 1, prev)));
  }, [maxSeats]);

  useEffect(() => {
    const onKey = (keyEvent) => {
      if (keyEvent.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const clamp = (value) => Math.min(Math.max(1, maxSeats), Math.max(1, value));
  const total = tickets * unitPrice;

  const handleSubmit = async (submitEvent) => {
    submitEvent.preventDefault();
    if (maxSeats <= 0) return;
    setSubmitting(true);
    setError("");
    try {
      await bookEvent(event.id, tickets, selectedTier?.id ?? null);
      onBooked();
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-black/75 p-4 backdrop-blur-sm"
      role="dialog"
      aria-modal="true"
      aria-label="Choose your seats"
    >
      <div className="w-full max-w-4xl overflow-hidden rounded-3xl border border-white/15 bg-surface shadow-2xl">
        {/* Top Banner */}
        <div className="relative flex items-center justify-between gap-4 border-b border-white/10 bg-gradient-to-r from-[#10236B] via-[#1B3FB5] to-[#12287A] px-6 py-5">
          <div className="flex items-center gap-4">
            <img
              src={eventImage(event)}
              alt={event.name}
              className="hidden h-14 w-24 rounded-xl object-cover ring-1 ring-white/20 sm:block"
            />
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-blue-200">
                Choose your seats · {formatDate(event.starts_at)}
              </p>
              <h2 className="mt-0.5 font-display text-2xl font-bold text-white">
                {event.name}
              </h2>
              <p className="text-sm text-blue-100/80">{event.venue}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-full border border-white/20 bg-white/10 px-3 py-1.5 text-xl leading-none text-white transition hover:bg-white/20"
            aria-label="Close"
          >
            &times;
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6">
          {error && (
            <p className="mb-4 rounded-2xl border border-danger/30 bg-danger/15 px-4 py-3 text-sm text-rose-200">
              {error}
            </p>
          )}

          <div className={`grid gap-6 ${hasTiers ? "lg:grid-cols-12" : ""}`}>
            {/* Left column: Ticket tiers */}
            <div className={hasTiers ? "space-y-4 lg:col-span-7" : "space-y-4"}>
              {hasTiers ? (
                <>
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h3 className="font-display text-lg font-semibold text-ink">
                      Ticket tiers ({tiers.length})
                    </h3>
                    <div className="inline-flex rounded-full border border-white/10 bg-surfaceElevated p-1 text-xs">
                      <button
                        type="button"
                        onClick={() => setSortBy("price")}
                        className={`rounded-full px-3 py-1 font-medium transition ${
                          sortBy === "price"
                            ? "bg-royal-500 text-white"
                            : "text-muted hover:text-ink"
                        }`}
                      >
                        Lowest price
                      </button>
                      <button
                        type="button"
                        onClick={() => setSortBy("stage")}
                        className={`rounded-full px-3 py-1 font-medium transition ${
                          sortBy === "stage"
                            ? "bg-royal-500 text-white"
                            : "text-muted hover:text-ink"
                        }`}
                      >
                        Closest to stage
                      </button>
                    </div>
                  </div>

                  <div className="space-y-2.5">
                    {sortedTiers.map((tier) => {
                      const soldOut = tier.seats_available <= 0;
                      const isSelected = selectedTier?.id === tier.id;
                      const meta = ZONE_META[tier.zone] ?? ZONE_META.ga;
                      const badge = getTierBadge(tier, tiers);

                      return (
                        <button
                          key={tier.id}
                          type="button"
                          disabled={soldOut}
                          onClick={() => setSelectedTierId(tier.id)}
                          className={`flex w-full items-center justify-between gap-4 rounded-2xl border p-4 text-left transition ${
                            soldOut
                              ? "cursor-not-allowed border-white/5 bg-white/[0.02] opacity-55"
                              : isSelected
                                ? "border-royal-500 bg-royal-500/15 shadow-glow"
                                : "border-white/10 bg-surfaceElevated hover:border-white/25"
                          }`}
                        >
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <span
                                className={`h-2.5 w-2.5 shrink-0 rounded-full ${meta.dot}`}
                              />
                              <span className="font-display text-base font-semibold text-ink">
                                {tier.name}
                              </span>
                              {badge && (
                                <span
                                  className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${badge.className}`}
                                >
                                  {badge.text}
                                </span>
                              )}
                            </div>
                            {tier.description && (
                              <p className="mt-1 text-xs text-muted">
                                {tier.description}
                              </p>
                            )}
                            <p className="mt-1.5 text-xs font-medium text-ink/80">
                              {soldOut
                                ? "0 seats remaining"
                                : `${tier.seats_available} of ${tier.total_seats} seats left`}
                            </p>
                          </div>

                          <div className="shrink-0 text-right">
                            <p className="text-lg font-bold text-ink">
                              {formatINR(tier.price)}
                            </p>
                            <p className="text-[11px] text-muted">per ticket</p>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                </>
              ) : (
                <div className="rounded-2xl border border-white/10 bg-surfaceElevated p-4">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="font-display text-base font-semibold text-ink">
                        Standard Admission
                      </p>
                      <p className="mt-1 text-xs text-muted">
                        {event.seats_available} seats remaining
                      </p>
                    </div>
                    <p className="text-lg font-bold text-ink">
                      {formatINR(event.ticket_price)}
                    </p>
                  </div>
                </div>
              )}
            </div>

            {/* Right column: Venue map */}
            {hasTiers && (
              <div className="lg:col-span-5">
                <VenueMap
                  tiers={tiers}
                  selectedTierId={selectedTier?.id}
                  onSelectTier={setSelectedTierId}
                />
              </div>
            )}
          </div>

          {/* Checkout footer */}
          <div className="mt-6 flex flex-wrap items-center justify-between gap-4 border-t border-white/10 pt-5">
            <div className="flex items-center gap-3">
              <span className="text-xs font-semibold uppercase tracking-wider text-muted">
                Tickets
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  className="btn-ghost h-10 w-10 !px-0 text-lg"
                  onClick={() => setTickets((value) => clamp(value - 1))}
                  disabled={tickets <= 1 || maxSeats <= 0}
                  aria-label="Fewer tickets"
                >
                  &minus;
                </button>
                <input
                  type="number"
                  min="1"
                  max={Math.max(1, maxSeats)}
                  className="input w-20 py-2 text-center font-semibold"
                  value={tickets}
                  onChange={(e) => setTickets(clamp(Number(e.target.value) || 1))}
                  disabled={maxSeats <= 0}
                />
                <button
                  type="button"
                  className="btn-ghost h-10 w-10 !px-0 text-lg"
                  onClick={() => setTickets((value) => clamp(value + 1))}
                  disabled={tickets >= maxSeats || maxSeats <= 0}
                  aria-label="More tickets"
                >
                  +
                </button>
              </div>
              {selectedTier && (
                <span className="hidden text-xs text-muted sm:inline">
                  {selectedTier.name} · {maxSeats} left
                </span>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-4">
              <div className="text-right">
                <p className="text-[11px] uppercase tracking-wider text-muted">
                  Total payable
                </p>
                <p className="text-2xl font-bold text-ink">{formatINR(total)}</p>
              </div>
              <button
                type="button"
                className="btn-ghost"
                onClick={onClose}
                disabled={submitting}
              >
                Cancel
              </button>
              <button
                type="submit"
                className="btn-primary"
                disabled={submitting || maxSeats <= 0}
              >
                {submitting ? "Booking…" : "Confirm booking"}
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
