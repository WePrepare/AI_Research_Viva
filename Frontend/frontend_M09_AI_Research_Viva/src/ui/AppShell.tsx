/**
 * The frame, standalone only: the rail and top bar the shell would draw, so a
 * screen on :5209 sits where it will sit in the product. Inside Platform_Shell
 * its own Frame replaces this, and the room is full-window in both
 * (`isM09Room`, which the shell's `useInRoom` can call).
 */

import { useEffect, useState } from "react";
import type { ReactNode } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";

import { Icon, type IconName } from "@ai/core";

import { isM09Room } from "../lib/paths";

const NAV: { to: string; label: string; icon: IconName; end?: boolean }[] = [
  { to: "/ai-research/today", label: "Today in AI", icon: "sparkles" },
  { to: "/ai-research", label: "AI research viva", icon: "student", end: true },
];

function useTheme(): ["light" | "dark", () => void] {
  const [theme, setTheme] = useState<"light" | "dark">(() =>
    document.documentElement.dataset.theme === "dark" ? "dark" : "light",
  );
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    try {
      localStorage.setItem("m09.theme", theme);
    } catch {
      /* private mode: this visit only */
    }
  }, [theme]);
  return [theme, () => setTheme((t) => (t === "dark" ? "light" : "dark"))];
}

function pageOf(pathname: string): { label: string; icon: IconName } {
  if (pathname.startsWith("/ai-research/today")) return { label: "Today in AI", icon: "sparkles" };
  if (/\/report$/.test(pathname)) return { label: "Your reports", icon: "document" };
  return { label: "AI research viva", icon: "sparkles" };
}

export function AppShell({ children }: { children: ReactNode }) {
  const location = useLocation();
  const [theme, toggle] = useTheme();

  if (isM09Room(location.pathname)) return <>{children}</>;
  const page = pageOf(location.pathname);

  return (
    <div className="grid min-h-screen grid-cols-[240px_minmax(0,1fr)] max-[900px]:grid-cols-1">
      <div className="border-r border-line bg-surface max-[900px]:hidden">
        <aside className="sticky top-0 flex h-screen flex-col px-3 pt-[18px] pb-3">
          <Link to="/ai-research/today" className="flex items-center gap-3 px-1 pb-[22px] no-underline">
            <img src="/logo.png" alt="" className="h-9" />
            <span>
              <b className="block text-base font-semibold tracking-[-0.01em] text-ink">WePrepare.</b>
              <small className="block text-xs leading-[1.3] text-ink-soft">Interview practice</small>
            </span>
          </Link>
          <nav aria-label="AI research" className="grid gap-0.5">
            {NAV.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end={item.end}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-[7px] text-sm no-underline ${
                    isActive ? "bg-brand-soft font-medium text-ink [&>svg]:text-brand" : "text-ink hover:bg-surface-sunken [&>svg]:text-ink-soft"
                  }`
                }
              >
                <Icon name={item.icon} size={18} />
                {item.label}
              </NavLink>
            ))}
          </nav>
          <p className="mt-auto px-3 text-xs leading-[1.5] text-ink-faint">
            M09 on its own port. In the product, the platform shell draws this rail.
          </p>
        </aside>
      </div>
      <div className="min-w-0">
        <header className="sticky top-0 z-10 flex h-14 items-center gap-3 border-b border-line bg-canvas px-8">
          <span className="flex items-center gap-2.5 text-sm font-medium text-ink">
            <Icon name={page.icon} size={18} className="text-ink-soft" />
            {page.label}
          </span>
          <button
            type="button"
            onClick={toggle}
            className="ml-auto grid h-9 w-9 cursor-pointer place-items-center rounded-full text-ink-soft hover:bg-surface-sunken hover:text-ink"
            aria-label={theme === "dark" ? "Switch to light theme" : "Switch to dark theme"}
          >
            <Icon name={theme === "dark" ? "sun" : "moon"} size={16} />
          </button>
        </header>
        <main className="px-14 pt-11 pb-20 max-[900px]:px-5">{children}</main>
      </div>
    </div>
  );
}
