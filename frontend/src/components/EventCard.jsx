import { categoryLabel, formatDate, formatINR } from "../lib/format";

const CATEGORY_STYLES = {
  concert: "bg-lavender-100 text-lavender-600",
  conference: "bg-emerald-100 text-emerald-700",
  sports: "bg-amber-100 text-amber-700",
  theatre: "bg-rose-100 text-rose-700",
};

export default function EventCard({ event, onBook }) {
  const soldOut = event.seats_available <= 0;

  return (
    <article className="card flex h-full flex-col">
      <div className="flex items-start justify-between gap-3">
        <span
          className={`rounded-full px-3 py-1 text-xs font-semibold ${
            CATEGORY_STYLES[event.category] ?? "bg-lavender-100 text-lavender-600"
          }`}
        >
          {categoryLabel(event.category)}
        </span>
        <span
          className={`text-xs font-medium ${soldOut ? "text-danger" : "text-muted"}`}
        >
          {soldOut ? "Sold out" : `${event.seats_available} seats left`}
        </span>
      </div>

      <h3 className="mt-4 font-display text-xl font-semibold leading-snug">
        {event.name}
      </h3>
      <p className="mt-1 text-sm text-muted">{event.venue}</p>
      <p className="mt-3 text-sm text-ink/70">{formatDate(event.starts_at)}</p>

      <div className="mt-auto flex items-center justify-between pt-5">
        <span className="text-lg font-semibold">{formatINR(event.ticket_price)}</span>
        {onBook && (
          <button
            type="button"
            className="btn-primary px-5 py-2"
            disabled={soldOut}
            onClick={() => onBook(event)}
          >
            {soldOut ? "Sold out" : "Book"}
          </button>
        )}
      </div>
    </article>
  );
}
