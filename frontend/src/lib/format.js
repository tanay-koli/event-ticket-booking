const inrFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 0,
});

export function formatINR(paise) {
  const rupees = (paise ?? 0) / 100;
  if (Number.isInteger(rupees)) {
    return inrFormatter.format(rupees);
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(rupees);
}

const dateFormatter = new Intl.DateTimeFormat("en-IN", {
  weekday: "short",
  day: "numeric",
  month: "short",
  hour: "numeric",
  minute: "2-digit",
});

export function formatDate(iso) {
  if (!iso) return "";
  return dateFormatter.format(new Date(iso));
}

const CATEGORY_LABELS = {
  concert: "Concert",
  conference: "Conference",
  sports: "Sports",
  theatre: "Theatre",
};

export const CATEGORY_OPTIONS = Object.entries(CATEGORY_LABELS).map(
  ([value, label]) => ({ value, label }),
);

export function categoryLabel(category) {
  return CATEGORY_LABELS[category] ?? category;
}

export const FALLBACK_IMAGES = {
  concert: "/images/events/concert-edm.jpg",
  conference: "/images/events/conference-tech.jpg",
  sports: "/images/events/sports-cricket.jpg",
  theatre: "/images/events/theatre-comedy.jpg",
};

export const EVENT_IMAGE_PRESETS = [
  { label: "EDM Arena", url: "/images/events/concert-edm.jpg" },
  { label: "Indie Stage", url: "/images/events/concert-indie.jpg" },
  { label: "Tech Summit", url: "/images/events/conference-tech.jpg" },
  { label: "Cricket Night", url: "/images/events/sports-cricket.jpg" },
  { label: "Football Bowl", url: "/images/events/sports-football.jpg" },
  { label: "Comedy & Theatre", url: "/images/events/theatre-comedy.jpg" },
];

export function eventImage(event) {
  return event?.image_url || FALLBACK_IMAGES[event?.category] || FALLBACK_IMAGES.concert;
}

export const ZONE_OPTIONS = [
  { value: "ga", label: "GA / General" },
  { value: "seated", label: "Seated Bowl" },
  { value: "vip", label: "VIP Deck" },
  { value: "fanpit", label: "Fanpit / Front" },
  { value: "lounge", label: "Hospitality Lounge" },
];

export const ZONE_META = {
  fanpit: {
    label: "Fanpit",
    dot: "bg-violet-400",
    badge: "bg-violet-500/20 text-violet-300 border-violet-400/30",
    fill: "#7C3AED",
    stroke: "#C4B5FD",
    rank: 1,
  },
  vip: {
    label: "VIP",
    dot: "bg-royal-400",
    badge: "bg-royal-500/20 text-royal-400 border-royal-400/30",
    fill: "#2563EB",
    stroke: "#93C5FD",
    rank: 2,
  },
  lounge: {
    label: "Lounge",
    dot: "bg-amber-400",
    badge: "bg-amber-500/20 text-amber-300 border-amber-400/30",
    fill: "#D97706",
    stroke: "#FCD34D",
    rank: 3,
  },
  seated: {
    label: "Seated",
    dot: "bg-emerald-400",
    badge: "bg-emerald-500/20 text-emerald-300 border-emerald-400/30",
    fill: "#059669",
    stroke: "#6EE7B7",
    rank: 4,
  },
  ga: {
    label: "GA",
    dot: "bg-slate-400",
    badge: "bg-white/10 text-slate-200 border-white/20",
    fill: "#334155",
    stroke: "#94A3B8",
    rank: 5,
  },
};

export function hasEventStarted(startsAt) {
  if (!startsAt) return false;
  return new Date(startsAt).getTime() <= Date.now();
}

export function getTierBadge(tier, allTiers) {
  if (tier.seats_available <= 0) {
    return { text: "Sold out", className: "bg-rose-500/20 text-rose-300 border-rose-400/30" };
  }
  const available = allTiers.filter((item) => item.seats_available > 0);
  const minPrice = available.length ? Math.min(...available.map((item) => item.price)) : null;

  if (tier.seats_available <= 10) {
    return {
      text: `Only ${tier.seats_available} left`,
      className: "bg-amber-500/20 text-amber-300 border-amber-400/30",
    };
  }
  if (minPrice !== null && tier.price === minPrice && available.length > 1) {
    return { text: "Cheapest", className: "bg-emerald-500/20 text-emerald-300 border-emerald-400/30" };
  }
  if (tier.zone === "fanpit") {
    return { text: "Closest to stage", className: "bg-violet-500/20 text-violet-300 border-violet-400/30" };
  }
  if (tier.zone === "vip") {
    return { text: "Best value", className: "bg-royal-500/20 text-blue-300 border-blue-400/30" };
  }
  return null;
}
