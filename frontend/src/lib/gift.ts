/**
 * "Send to a friend": a link that carries one page of Evangelia and a short
 * note from the person sending it, opened on /gift/ (as Ochorus's gift links,
 * ochorus/frontend/src/lib/gift.ts).
 *
 * Nothing is stored: the whole gift rides in the link's fragment
 * (`/gift/#g=<payload>`), which browsers never send to a server. Everything
 * in a link is untrusted, so decoding re-checks every field, the page must be
 * a path on this site, and the page shows the name and note as text only.
 */

export const NAME_MAX = 40;
export const NOTE_MAX = 280;
const TITLE_MAX = 160;

export interface Gift {
	/** The page's localized path on this site, such as `/es/questions/does-god-exist/`. */
	path: string;
	title: string;
	/** The sender's first name, optional. */
	from: string;
	note: string;
}

/** Trim, drop control characters, squeeze spaces (newlines kept in notes) and cut to `max`. */
export function clean(value: unknown, max: number, keepNewlines = false): string {
	if (typeof value !== 'string') return '';
	// eslint-disable-next-line no-control-regex
	let s = value.replace(keepNewlines ? /[\u0000-\u0009\u000B-\u001F\u007F]/g : /[\u0000-\u001F\u007F]/g, ' ');
	s = s.replace(/[ \t]+/g, ' ');
	if (keepNewlines) s = s.replace(/\n{3,}/g, '\n\n');
	return Array.from(s.trim()).slice(0, max).join('').trim();
}

/** A path on this site: starts with one slash, plain URL characters, no scheme, no `..`. */
export function isSitePath(path: unknown): path is string {
	return (
		typeof path === 'string' &&
		path.length <= 300 &&
		/^\/(?!\/)[A-Za-z0-9\-._~/%]*$/.test(path) &&
		!path.includes('..')
	);
}

function toBase64Url(text: string): string {
	const bytes = new TextEncoder().encode(text);
	let bin = '';
	for (const b of bytes) bin += String.fromCharCode(b);
	return btoa(bin).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

function fromBase64Url(data: string): string {
	const b64 = data.replace(/-/g, '+').replace(/_/g, '/');
	const bin = atob(b64 + '='.repeat((4 - (b64.length % 4)) % 4));
	return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
}

/** The fragment payload for a gift. */
export function encodeGift(gift: Gift): string {
	return toBase64Url(
		JSON.stringify({
			p: gift.path,
			t: clean(gift.title, TITLE_MAX),
			f: clean(gift.from, NAME_MAX),
			n: clean(gift.note, NOTE_MAX, true)
		})
	);
}

/** A gift from a link's fragment (`#g=...`), or null when it is missing or not valid. */
export function decodeGift(hash: string): Gift | null {
	const match = /(?:^#|&)g=([A-Za-z0-9_-]+)/.exec(hash);
	if (!match) return null;
	try {
		const raw = JSON.parse(fromBase64Url(match[1]));
		if (!raw || typeof raw !== 'object' || !isSitePath(raw.p)) return null;
		const title = clean(raw.t, TITLE_MAX);
		if (!title) return null;
		return { path: raw.p, title, from: clean(raw.f, NAME_MAX), note: clean(raw.n, NOTE_MAX, true) };
	} catch {
		return null;
	}
}

/** The full link to send: the gift page in the sender's language with the gift in its fragment. */
export function giftUrl(siteUrl: string, giftPagePath: string, gift: Gift): string {
	return `${siteUrl}${giftPagePath}#g=${encodeGift(gift)}`;
}
