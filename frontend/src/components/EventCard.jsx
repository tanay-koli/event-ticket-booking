import {
  categoryLabel,
  eventImage,
  formatDate,
  formatINR,
  hasEventStarted,
} from "../lib/format";

const CATEGORY_BADGES = {
  concert: "bg-royal-500/90 text-white",
  conference: "bg-emerald-500/90 text-white",
  sports: "bg-amber-500/90 text-slate-950",
  theatre: "bg-violet-500/90 text-white",
};

export default function EventCard({ event, onBook }) {
  const soldOut = event.seats_available <= 0;
  const started = hasEventStarted(event.starts_at);
  const unavailable = soldOut || started;
  const tiers = event.tiers ?? [];
  const hasTiers = tiers.length > 0;
  const lowStock = !unavailable && event.seats_available <= 15;

  return (
    <article className="group flex h-full flex-col overflow-hidden rounded-3xl border border-white/10 bg-surface shadow-card transition duration-200 hover:-translate-y-0.5 hover:border-royal-500/40">
      <div className="relative aspect-[16/9] w-full overflow-hidden bg-surfaceElevated">
        <img
          src={eventImage(event)}
          alt={event.name}
          className="h-full w-full object-cover transition duration-300 group-hover:scale-[1.03]"
          loading="lazy"
        />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-bg/85 via-bg/15 to-transparent" />

        <div className="absolute left-3 top-3 flex flex-wrap gap-1.5">
          <span
            className={`rounded-full px-3 py-1 text-xs font-semibold shadow-sm ${
              CATEGORY_BADGES[event.category] ?? "bg-royal-500 text-white"
            }`}
          >
            {categoryLabel(event.category)}
          </span>
          {started ? (
            <span className="rounded-full bg-white px-3 py-1 text-xs font-bold text-slate-900 shadow-sm">
              Past event
            </span>
          ) : soldOut ? (
            <span className="rounded-full bg-danger px-3 py-1 text-xs font-bold text-white shadow-sm">
              Sold out
            </span>
          ) : lowStock ? (
            <span className="rounded-full bg-white px-3 py-1 text-xs font-bold text-slate-900 shadow-sm">
              Only {event.seats_available} left
            </span>
          ) : null}
        </div>

        <span className="absolute bottom-3 left-3 rounded-full border border-white/15 bg-black/70 px-3 py-1 text-xs font-medium text-white backdrop-blur-sm">
          {hasTiers ? `${tiers.length} tiers · ` : ""}
          {event.seats_available} seats left
        </span>

        <span className="absolute bottom-0 right-0 rounded-tl-2xl bg-white px-3.5 py-1.5 text-xs font-bold text-slate-950 shadow-sm">
          {formatINR(event.ticket_price)}
          {hasTiers ? " onwards" : ""}
        </span>
      </div>

      <div className="flex flex-1 flex-col p-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-royal-400">
          {formatDate(event.starts_at)}
        </p>
        <h3 className="mt-1.5 font-display text-xl font-semibold leading-snug text-ink">
          {event.name}
        </h3>
        <p className="mt-1 text-sm text-muted">{event.venue}</p>

        {hasTiers && (
          <div className="mt-4 flex flex-wrap gap-1.5">
            {tiers.map((tier) => {
              const tierSoldOut = tier.seats_available <= 0;
              return (
                <span
                  key={tier.id}
                  className={`rounded-xl border px-2.5 py-1 text-[11px] font-medium ${
                    tierSoldOut
                      ? "border-white/5 bg-white/5 text-muted/60 line-through"
                      : "border-white/10 bg-surfaceElevated text-ink/90"
                  }`}
                >
                  {tier.name} · {formatINR(tier.price)} (
                  {tierSoldOut ? "Sold out" : `${tier.seats_available} left`})
                </span>
              );
            })}
          </div>
        )}

        <div className="mt-auto flex items-center justify-between border-t border-white/10 pt-4">
          <div>
            <p className="text-[11px] uppercase tracking-wider text-muted">
              {hasTiers ? "Starting at" : "Ticket price"}
            </p>
            <p className="text-lg font-bold text-ink">
              {formatINR(event.ticket_price)}
            </p>
          </div>
          {onBook && (
            <button
              type="button"
              className="btn-primary px-5 py-2.5"
              disabled={unavailable}
              onClick={() => onBook(event)}
            >
              {started
                ? "Event started"
                : soldOut
                  ? "Sold out"
                  : hasTiers
                    ? "Choose seats"
                    : "Book"}
            </button>
          )}
        </div>
      </div>
    </article>
  );
}
