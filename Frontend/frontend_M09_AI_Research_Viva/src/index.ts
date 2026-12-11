/**
 * M09 — AI Research Viva · public surface.
 *
 * Anything not exported here is private to this module. Platform_Shell mounts
 * `m09Routes`; `isM09Room` lets its frame go full-window for the viva room;
 * `useEdition` is for the Today card on the shell's home page (FR-9.11), which
 * the design has not drawn yet.
 */

export { m09Routes, isM09Room, paths as m09Paths } from "./routes";
export { useEdition } from "./api";
export type { DailyCard, Edition } from "./types";
