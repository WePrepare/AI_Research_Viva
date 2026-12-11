/**
 * M09 running alone on :5209.
 *
 * Same routes and components as the shell mounts. This file only supplies the
 * providers the shell would otherwise own, and the standalone frame.
 */

import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";

import { ensureSession } from "@ai/core";

import { m09Routes } from "./routes";
import { AppShell } from "./ui/AppShell";
// One stylesheet, on purpose: theme.css imports @ai/core/styles.css itself so
// Tailwind sees a single entry graph and generates utilities from both.
import "./ui/theme.css";

// Alone there is no sign-in: this browser is one student. The dev session is
// honoured by the backend only under AI_AUTH_MODE=dev.
ensureSession({ role: "student", subject: "m09-student", name: "Student" });

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { staleTime: 30_000, retry: 1, refetchOnWindowFocus: false },
  },
});

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppShell>
          <Routes>
            <Route index element={<Navigate to="/ai-research/today" replace />} />
            {m09Routes}
            <Route
              path="*"
              element={
                <p className="text-sm text-ink-soft">
                  There is nothing at this address. M09's pages are under /ai-research.
                </p>
              }
            />
          </Routes>
        </AppShell>
      </BrowserRouter>
    </QueryClientProvider>
  </StrictMode>,
);
