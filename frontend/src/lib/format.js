const inrFormatter = new Intl.NumberFormat("en-IN", {
  style: "currency",
  currency: "INR",
  maximumFractionDigits: 2,
});

export function formatINR(paise) {
  return inrFormatter.format((paise ?? 0) / 100);
}

const dateFormatter = new Intl.DateTimeFormat("en-IN", {
  dateStyle: "medium",
  timeStyle: "short",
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
