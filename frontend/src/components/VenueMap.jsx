import { useState } from "react";

import { ZONE_META, formatINR } from "../lib/format";

const ZONE_LAYOUT = [
  { zone: "fanpit", label: "FANPIT", x: 65, y: 74, w: 230, h: 46, rx: 12 },
  { zone: "vip", label: "VIP DECK", x: 50, y: 132, w: 175, h: 58, rx: 14 },
  { zone: "lounge", label: "LOUNGE", x: 235, y: 132, w: 75, h: 58, rx: 14 },
  { zone: "seated", label: "SEATED BOWL", x: 40, y: 202, w: 280, h: 54, rx: 14 },
  { zone: "ga", label: "GENERAL ADMISSION (GA)", x: 30, y: 268, w: 300, h: 66, rx: 16 },
];

export default function VenueMap({ tiers, selectedTierId, onSelectTier }) {
  const [zoom, setZoom] = useState(1);

  const tierByZone = {};
  for (const tier of tiers) {
    if (!tierByZone[tier.zone] || tier.seats_available > 0) {
      if (!tierByZone[tier.zone]) {
        tierByZone[tier.zone] = tier;
      }
    }
  }
  const selectedTier = tiers.find((t) => t.id === selectedTierId);
  const selectedZone = selectedTier?.zone;

  return (
    <div className="flex flex-col rounded-2xl border border-white/10 bg-[#0B0D14] p-4">
      <div className="mb-3 flex items-center justify-between gap-2">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-muted">
            Interactive venue map
          </p>
          <p className="text-xs text-muted/80">
            Click a zone to select its tier
          </p>
        </div>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            className="rounded-lg border border-white/10 bg-white/5 px-2.5 py-1 text-xs font-semibold text-ink hover:bg-white/10"
            onClick={() => setZoom((z) => Math.max(0.85, Number((z - 0.15).toFixed(2))))}
            aria-label="Zoom out venue map"
          >
            &minus;
          </button>
          <button
            type="button"
            className="rounded-lg border border-white/10 bg-white/5 px-2.5 py-1 text-xs font-semibold text-ink hover:bg-white/10"
            onClick={() => setZoom(1)}
          >
            Fit
          </button>
          <button
            type="button"
            className="rounded-lg border border-white/10 bg-white/5 px-2.5 py-1 text-xs font-semibold text-ink hover:bg-white/10"
            onClick={() => setZoom((z) => Math.min(1.3, Number((z + 0.15).toFixed(2))))}
            aria-label="Zoom in venue map"
          >
            +
          </button>
        </div>
      </div>

      <div className="overflow-hidden rounded-xl border border-white/5 bg-[#07080D] p-2">
        <svg
          viewBox="0 0 360 350"
          className="mx-auto w-full max-w-[340px] transition-transform duration-200"
          style={{ transform: `scale(${zoom})`, transformOrigin: "center center" }}
          role="img"
          aria-label="Venue seating and zone map"
        >
          {/* Stage */}
          <rect
            x="70"
            y="14"
            width="220"
            height="40"
            rx="12"
            fill="#1D4ED8"
            stroke="#60A5FA"
            strokeWidth="1.5"
          />
          <text
            x="180"
            y="38"
            textAnchor="middle"
            fill="#FFFFFF"
            fontSize="12"
            fontWeight="700"
            letterSpacing="2.5"
          >
            STAGE
          </text>

          {ZONE_LAYOUT.map((shape) => {
            const matchedTier = tierByZone[shape.zone];
            const meta = ZONE_META[shape.zone] ?? ZONE_META.ga;
            const isSelected = selectedZone === shape.zone;
            const hasTier = Boolean(matchedTier);
            const soldOut = hasTier && matchedTier.seats_available <= 0;

            return (
              <g
                key={shape.zone}
                onClick={() => {
                  if (matchedTier && !soldOut) {
                    onSelectTier(matchedTier.id);
                  }
                }}
                className={hasTier && !soldOut ? "cursor-pointer" : "cursor-default"}
              >
                <rect
                  x={shape.x}
                  y={shape.y}
                  width={shape.w}
                  height={shape.h}
                  rx={shape.rx}
                  fill={hasTier ? meta.fill : "#151823"}
                  fillOpacity={isSelected ? 0.95 : hasTier ? (soldOut ? 0.25 : 0.45) : 0.35}
                  stroke={isSelected ? "#FFFFFF" : hasTier ? meta.stroke : "#2A2F42"}
                  strokeWidth={isSelected ? 2.5 : 1.2}
                />
                <text
                  x={shape.x + shape.w / 2}
                  y={shape.y + shape.h / 2 - (hasTier ? 4 : -4)}
                  textAnchor="middle"
                  fill={hasTier ? "#FFFFFF" : "#6B7280"}
                  fontSize="10.5"
                  fontWeight="700"
                  letterSpacing="0.8"
                >
                  {matchedTier ? matchedTier.name.toUpperCase() : shape.label}
                </text>
                {hasTier && (
                  <text
                    x={shape.x + shape.w / 2}
                    y={shape.y + shape.h / 2 + 12}
                    textAnchor="middle"
                    fill={soldOut ? "#FDA4AF" : "#E2E8F0"}
                    fontSize="10"
                    fontWeight="600"
                  >
                    {soldOut
                      ? "Sold out"
                      : `${formatINR(matchedTier.price)} · ${matchedTier.seats_available} left`}
                  </text>
                )}
              </g>
            );
          })}
        </svg>
      </div>

      <p className="mt-2.5 text-center text-[11px] text-muted">
        Indicative venue layout, not to scale.
      </p>
    </div>
  );
}
