/// <reference types="vite/client" />

/**
 * Global env typing for this app. `@ai/core` ships TypeScript source, so tsc
 * checks its files too and the augmentation has to be global.
 */

interface ImportMetaEnv {
  readonly VITE_API_BASE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

/**
 * True only under `npm run dev:fixtures` (vite.config.ts). Inside
 * Platform_Shell nothing defines it, so read it through `isSampleData()`
 * (lib/sample.ts), which treats "not defined" as false.
 */
declare const __M09_FIXTURES__: boolean | undefined;
