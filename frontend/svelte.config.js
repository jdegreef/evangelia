import adapter from '@sveltejs/adapter-static';

/** @type {import('@sveltejs/kit').Config} */
const config = {
	kit: {
		// Static site: public pages are prerendered for search engines (their
		// load functions call the Django API during the build); sign-in pages
		// run in the browser only. The output is served from Render's static
		// site behind Cloudflare (docs/deploy.md).
		adapter: adapter({ fallback: '200.html' }),
		paths: { relative: false },
		prerender: {
			// Each language's home page, from which the crawl finds the rest.
			entries: ['*', '/es/'],
			handleMissingId: 'warn',
			handleUnseenRoutes: 'warn'
		}
	}
};

export default config;
