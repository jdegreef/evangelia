/**
 * The church website widget, as Ochorus's "Today" widget
 * (ochorus/frontend/static/embed.js, src/lib/embed.ts): a church pastes one
 * tag and its site shows Evangelia's Question of the week or Testimony of
 * the week, in a small iframe of /embed/question/ or /embed/testimony/.
 *
 *   <script src="https://evangelia.life/embed.js" data-widget="question" data-lang="es" async></script>
 *
 * The pick changes every Monday and is the same for every visitor: the
 * week's number since a fixed Monday, modulo the list. Nothing personal is
 * loaded in the frame; links open evangelia.life in a new tab.
 */

/** Sent by the frame to embed.js so the iframe fits its card. Keep in step with static/embed.js. */
export const EMBED_HEIGHT_MESSAGE = 'evangelia:embed-height';
export const WIDGETS = ['question', 'testimony'] as const;
export type Widget = (typeof WIDGETS)[number];

const MONDAY = Date.UTC(2024, 0, 1); // a Monday

/** Weeks since 2024-01-01 (Mondays), for the date's own calendar day. */
export function weekNumber(date: Date): number {
	const day = Date.UTC(date.getFullYear(), date.getMonth(), date.getDate());
	return Math.floor((day - MONDAY) / (7 * 86_400_000));
}

/** This week's item, the same for everyone. */
export function pickOfWeek<T>(items: T[], date: Date): T | undefined {
	if (!items.length) return undefined;
	const n = weekNumber(date);
	return items[((n % items.length) + items.length) % items.length];
}

/** The snippet a church pastes. */
export function snippet(site: string, widget: Widget, lang: string): string {
	return `<script src="${site}/embed.js" data-widget="${widget}" data-lang="${lang}" async></script>`;
}
