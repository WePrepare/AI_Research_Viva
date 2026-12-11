/**
 * Two small instruments: the live level meter beside "You're speaking" and
 * "Listening", and StandBars, the thin bars with a band word (screens 4, 6).
 */

import { useEffect, useRef } from "react";

import type { StandRow } from "../types";
import { BAND_LABEL } from "../lib/format";

/** The design's resting shape, for a meter that is not hearing anything. */
const REST = [6, 12, 16, 9, 13];

/**
 * Five 3 px bars that follow the microphone. It moves only while the student
 * speaks, which is the one kind of motion the calm rule allows: something the
 * student did. Heights are written per frame to the DOM, not through React.
 */
export function Levels({ level, live }: { level: () => number; live: boolean }) {
  const bars = useRef<(HTMLElement | null)[]>([]);
  useEffect(() => {
    if (!live) {
      bars.current.forEach((bar, i) => bar && (bar.style.height = `${Math.round(REST[i]! * 0.5)}px`));
      return;
    }
    let frame = 0;
    const shape = [0.45, 0.8, 1, 0.65, 0.85];
    const tick = () => {
      const l = Math.min(1, Math.max(0, level()));
      bars.current.forEach((bar, i) => {
        if (bar) bar.style.height = `${Math.round(4 + 12 * l * shape[i]!)}px`;
      });
      frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [live, level]);

  return (
    <span aria-hidden className="inline-flex h-4 items-end gap-[3px]">
      {REST.map((h, i) => (
        <i
          key={i}
          ref={(el) => {
            bars.current[i] = el;
          }}
          className="block w-[3px] rounded-[2px] bg-brand"
          style={{ height: `${h}px` }}
        />
      ))}
    </span>
  );
}

/**
 * Thin bars with a band word, never a percentage (rule 9). The bar's length
 * comes from the band's evidence; the words say what it means. `notes` puts
 * the report's reason ("sized the cache") where the band word goes.
 */
export function StandBars({ rows, notes = false, wide = false }: { rows: StandRow[]; notes?: boolean; wide?: boolean }) {
  return (
    <ul className="mt-3.5 grid gap-[11px]">
      {rows.map((row) => (
        <li
          key={row.domain + row.label}
          className={`grid items-center gap-3 text-[13.5px] ${wide ? "grid-cols-[minmax(0,1fr)_150px]" : "grid-cols-[minmax(0,1fr)_86px]"}`}
        >
          <span className={row.band === "untested" && !notes ? "text-ink-faint" : "text-ink"}>
            {row.label}
            <span aria-hidden className="mt-1 block h-1.5 overflow-hidden rounded-full border border-line bg-surface-sunken">
              {row.band !== "untested" && (
                <span
                  className={`block h-full rounded-full ${row.band === "not_yet" ? "bg-mastery-weak" : "bg-brand"}`}
                  style={{ width: `${Math.round(Math.min(1, Math.max(0.04, row.fill)) * 100)}%` }}
                />
              )}
            </span>
          </span>
          <small className="text-xs text-ink-faint">{notes && row.note ? row.note : BAND_LABEL[row.band]}</small>
        </li>
      ))}
    </ul>
  );
}
