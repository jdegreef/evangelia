/**
 * The daily post for a WhatsApp channel or group (/share/daily/), as Ochorus's
 * WhatsApp helper: one short post a day, written from the site's own pages,
 * ready to copy. Questions run Monday to Saturday in their published order;
 * Sunday is a true testimony when there is one. The same date always gives the
 * same post, so a channel owner can plan the week ahead.
 */

export type DailyItem = {
  kind: "question" | "testimony";
  title: string;
  summary: string;
  path: string;
};

const DAY_MS = 86_400_000;
const EPOCH = Date.UTC(2026, 0, 4); // a Sunday

/** Days since the epoch for a local date given as YYYY-MM-DD. */
export function dayNumber(iso: string): number {
  const [y, m, d] = iso.split("-").map(Number);
  return Math.floor((Date.UTC(y, m - 1, d) - EPOCH) / DAY_MS);
}

const mod = (n: number, k: number) => ((n % k) + k) % k;

/** The item for a date: a testimony on Sundays (when any exist), else a question. */
export function pick(
  iso: string,
  questions: DailyItem[],
  testimonies: DailyItem[],
): DailyItem | null {
  const day = dayNumber(iso);
  const week = Math.floor(day / 7);
  const weekday = mod(day, 7); // 0 = Sunday
  if (weekday === 0 && testimonies.length)
    return testimonies[mod(week, testimonies.length)];
  if (!questions.length)
    return testimonies.length
      ? testimonies[mod(week, testimonies.length)]
      : null;
  // Six questions a week, or seven when there are no testimonies.
  const slot = testimonies.length ? week * 6 + weekday - 1 : day;
  return questions[mod(slot, questions.length)];
}

/** The post itself, in WhatsApp's formatting (*bold*). */
export function postText(
  item: DailyItem,
  url: string,
  lead: string,
  more: string,
): string {
  const parts = [`${lead}`, `*${item.title.trim()}*`];
  if (item.summary.trim()) parts.push(item.summary.trim());
  parts.push(`${more} ${url}`);
  return parts.join("\n\n");
}

/** YYYY-MM-DD for a date `offset` days after `iso`. */
export function addDays(iso: string, offset: number): string {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d) + offset * DAY_MS)
    .toISOString()
    .slice(0, 10);
}
