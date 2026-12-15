/** Small helpers for the prayer wall (/prayer-wall/). */

/** A wall date (YYYY-MM-DD) as "15 Dec" in the reader's language. */
export function formatDate(iso: string, locale: string): string {
  const [y, mo, d] = iso.split("-").map(Number);
  if (!y || !mo || !d) return "";
  return new Date(Date.UTC(y, mo - 1, d)).toLocaleDateString(locale, {
    day: "numeric",
    month: "short",
    timeZone: "UTC",
  });
}
