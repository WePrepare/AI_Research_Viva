import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

import { m09Fixtures } from "./fixtures/plugin";

/**
 * M09 — AI Research Viva, on its reserved port 5209 (PORTS.txt).
 *
 * This repo holds one module, so this is the app. Platform_Shell mounts the
 * same `src/routes.tsx`, so what you fix here is what students get.
 *
 * Two ways to run it:
 *
 *   npm run dev            against the M09 backend on :8109 (and M11 on :8111)
 *   npm run dev:fixtures   against the sample data in fixtures/, no backend
 *
 * The second exists because the screens were built before the backend: it
 * answers the same /v1 routes over real HTTP, so the components cannot tell
 * the difference, and it never ships (it is a dev-server plugin, not code in
 * src/). Every page in that mode carries a "Sample data" line, so a
 * screenshot of it can never pass for the real thing.
 */
const API_TARGET = process.env.VITE_API_BASE ?? "http://127.0.0.1:8109";
/** M11, the voice engine (PORTS.txt 8111): the interviewer's voice and the recogniser. */
const VOICE_TARGET = process.env.VITE_VOICE_BASE ?? "http://127.0.0.1:8111";

export default defineConfig(({ mode }) => {
  const fixtures = mode === "fixtures";
  return {
    plugins: [react(), tailwindcss(), ...(fixtures ? [m09Fixtures()] : [])],
    define: {
      __M09_FIXTURES__: JSON.stringify(fixtures),
    },
    optimizeDeps: {
      // @ai/core ships TypeScript source rather than a build, so Vite must
      // transform it instead of pre-bundling it as an opaque dependency.
      exclude: ["@ai/core"],
      // Core's talking head imports this renderer, which needs jszip pre-bundled
      // (M20's vite.config.ts, 2026-10-28).
      include: ["@myned-ai/gsplat-flame-avatar-renderer"],
    },
    server: {
      port: 5209,
      strictPort: true,
      // One origin for the browser, so CORS never comes up. The voice first:
      // the first key that matches wins, and "/v1" would answer it from M09.
      proxy: {
        "/v1/voice": { target: VOICE_TARGET, changeOrigin: true },
        ...(fixtures
          ? {}
          : {
              "/v1": { target: API_TARGET, changeOrigin: true },
              "/health": { target: API_TARGET, changeOrigin: true },
            }),
      },
    },
    preview: { port: 5209, strictPort: true },
  };
});
