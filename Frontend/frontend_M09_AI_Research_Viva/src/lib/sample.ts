/**
 * Whether this page is showing the fixtures' sample data (`npm run
 * dev:fixtures`). Inside Platform_Shell nothing defines the constant, so the
 * `typeof` guard reads it as false rather than throwing.
 */
export function isSampleData(): boolean {
  return typeof __M09_FIXTURES__ !== "undefined" && __M09_FIXTURES__ === true;
}
