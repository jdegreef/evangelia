import adapter from '@sveltejs/adapter-static';
import { readFileSync } from 'node:fs';

// Every language the site speaks (project.inlang/settings.json), so each one's
// pages are prerendered for search engines rather than drawn in the browser.
const { baseLocale, locales } = JSON.parse(readFileSync(new URL('./project.inlang/settings.json', import.meta.url), 'utf8'));
const others = locales.filter((locale) => locale !== baseLocale);

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// Static site: public pages are prerendered for search engines (their
		// load functions call the Django API during the build); sign-in pages
		// run in the browser only. The output is served from Render's static
		// site behind Cloudflare (docs/deploy.md), which answers an address with
		// no file with 404.html: that starts the app, so a piece published
		// since the last build still opens.
		adapter: adapter({ fallback: '404.html' }),
		paths: { relative: false },
		prerender: {
			// Each language's home page, from which the crawl finds the rest.
			entries: ['*', '/gift/', ...others.flatMap((locale) => [`/${locale}/`, `/${locale}/gift/`])],
			handleMissingId: 'warn',
			// A broken link in an editor's Markdown (a page not written yet, or
			// one from a section still to ship) warns rather than failing the
			// whole deploy. Other errors still fail the build.
			handleHttpError: ({ status, path, referrer, message }) => {
				if (status === 404 && referrer) {
					console.warn(`Broken link: ${path} (linked from ${referrer})`);
					return;
				}
				throw new Error(message);
			},
			handleUnseenRoutes: 'warn'
		}
	}
};

export default config;
