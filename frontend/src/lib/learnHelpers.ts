import { owbUrl } from "./scripture";
/** Pure helpers for courses, plans and presentations (tested in learnHelpers.test.ts). */

/** A YouTube or Vimeo link as an embeddable player URL, or null for anything else. */
export function videoEmbedUrl(url: string): string | null {
  let u: URL;
  try {
    u = new URL(url);
  } catch {
    return null;
  }
  const host = u.hostname.replace(/^www\.|^m\./, "");
  let id: string | null = null;
  if (host === "youtu.be") id = u.pathname.slice(1);
  else if (host === "youtube.com" || host === "youtube-nocookie.com") {
    id =
      u.searchParams.get("v") ??
      /^\/(?:embed|shorts|live)\/([^/]+)/.exec(u.pathname)?.[1] ??
      null;
  }
  if (id && /^[\w-]{6,20}$/.test(id))
    return `https://www.youtube-nocookie.com/embed/${id}`;
  if (host === "vimeo.com" || host === "player.vimeo.com") {
    const vimeo = /(\d{5,})/.exec(u.pathname)?.[1];
    if (vimeo) return `https://player.vimeo.com/video/${vimeo}`;
  }
  return null;
}

/**
 * Where to read a reference on openwordbible.org: its chapter page in the
 * reader's language, e.g. JHN.3.16 -> /read/JHN/3/ (Spanish under /es/).
 */
export function owbReadUrl(ref: string, locale: string, site: string): string {
  // The chapter, whatever verses the reference names; scripture.ts builds every Open Word Bible link.
  return owbUrl(ref.split(".").slice(0, 2).join("."), locale, site);
}

/** Index of the slide to show after a key press, or null when the key isn't a slide key. */
export function slideForKey(
  key: string,
  index: number,
  count: number,
): number | null {
  if (["ArrowRight", "PageDown", " "].includes(key))
    return Math.min(index + 1, count - 1);
  if (["ArrowLeft", "PageUp"].includes(key)) return Math.max(index - 1, 0);
  if (key === "Home") return 0;
  if (key === "End") return count - 1;
  return null;
}
