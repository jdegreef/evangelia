import type { Handle } from '@sveltejs/kit';
import { paraglideMiddleware } from '$lib/paraglide/server';
import { textDirection } from '$lib/languages';

const PRELOAD_FONTS = /\/(fraunces|hanken-grotesk)-latin-wght-normal[^/]*\.woff2$/;

export const handle: Handle = ({ event, resolve }) =>
	paraglideMiddleware(event.request, ({ request, locale }) => {
		event.request = request;
		return resolve(event, {
			// Preload the two faces every page opens with (Latin, variable), so
			// headings and the interface don't wait for the CSS to ask for them.
			// The other subsets and the reading face load as the page needs them.
			preload: ({ type, path }) =>
				type === 'js' || type === 'css' || (type === 'font' && PRELOAD_FONTS.test(path)),
			transformPageChunk: ({ html }) =>
				html.replace('%paraglide.lang%', locale).replace('%paraglide.dir%', textDirection(locale))
		});
	});
