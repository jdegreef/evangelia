/**
 * Links to Logia (logia.faith), the sister site that sets each verse beside
 * two thousand years of commentary. Logia is in English for now and covers
 * some books, so a link appears only for English readers and only where a
 * chapter page exists (logia-coverage.json, from scripts/logia-coverage.mjs).
 * Logia's chapter URLs are /jhn/3/ with a verse anchor #v16.
 */
import coverage from "./logia-coverage.json";

export const LOGIA_SITE = "https://logia.faith";
const LANGUAGES = ["en"];

function covers(book: string, chapter: number): boolean {
  const spans = (coverage as Record<string, string>)[book];
  if (!spans) return false;
  return spans.split(",").some((span) => {
    const [a, b = a] = span.split("-").map(Number);
    return chapter >= a && chapter <= b;
  });
}

/** The Logia page for a reference (JHN.3.16, JHN.3.16-18, JHN.3), or null. */
export function logiaUrl(ref: string, locale: string): string | null {
  if (!LANGUAGES.includes(locale)) return null;
  const m = /^([1-3]?[A-Z]{2,3})\.(\d+)(?:\.(\d+))?/.exec(ref);
  if (!m || !covers(m[1], Number(m[2]))) return null;
  return `${LOGIA_SITE}/${m[1].toLowerCase()}/${m[2]}/${m[3] ? `#v${m[3]}` : ""}`;
}
