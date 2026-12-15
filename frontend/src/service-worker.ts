/// <reference types="@sveltejs/kit" />
/// <reference no-default-lib="true"/>
/// <reference lib="esnext" />
/// <reference lib="webworker" />
/**
 * Evangelia's service worker, so the site installs as an app and pages
 * already read open again with no signal (as Logia's web/sw.js):
 *
 * - The app's scripts and styles (`build`, named by their content) are kept
 *   when the worker installs and served from the cache.
 * - Pages: the network first, and a copy of each page read kept (the last
 *   MAX_PAGES), so it opens offline; with neither, the offline page.
 * - A course or plan kept for offline ($lib/offline) is in its own cache,
 *   never trimmed.
 * - Anything else, and anything on another site (the API, sign-in), is left
 *   to the browser. Offline, the layout turns links into full page loads so
 *   a page comes from here rather than from the API.
 */
import { build, files, version } from '$service-worker';

const sw = self as unknown as ServiceWorkerGlobalScope;
const ASSETS = `assets-${version}`;
const PAGES = 'pages';
const KEPT = 'kept';
const MAX_PAGES = 150;
// /_app/env.js holds the public settings; the adapter writes it beside the build.
const ENV = '/_app/env.js';
const SHELL = [...build, ENV, ...files.filter((f) => /\.(svg|png|webmanifest)$/.test(f)), '/offline/'];

sw.addEventListener('install', (event) => {
	event.waitUntil(
		caches
			.open(ASSETS)
			.then((cache) => cache.addAll(SHELL))
			.then(() => sw.skipWaiting())
	);
});

sw.addEventListener('activate', (event) => {
	event.waitUntil(
		caches
			.keys()
			.then((keys) => Promise.all(keys.filter((k) => k.startsWith('assets-') && k !== ASSETS).map((k) => caches.delete(k))))
			.then(() => sw.clients.claim())
	);
});

async function trim(cache: Cache) {
	const keys = await cache.keys();
	for (const key of keys.slice(0, Math.max(0, keys.length - MAX_PAGES))) await cache.delete(key);
}

async function page(request: Request): Promise<Response> {
	const url = new URL(request.url);
	const key = url.origin + url.pathname;
	try {
		const response = await fetch(request);
		if (response.ok && response.type === 'basic') {
			const cache = await caches.open(PAGES);
			await cache.put(key, response.clone());
			trim(cache);
		}
		return response;
	} catch {
		const kept = (await caches.match(key, { cacheName: KEPT })) ?? (await caches.match(key, { cacheName: PAGES }));
		return kept ?? (await caches.match('/offline/')) ?? Response.error();
	}
}

sw.addEventListener('fetch', (event) => {
	const request = event.request;
	if (request.method !== 'GET') return;
	const url = new URL(request.url);
	if (url.origin !== sw.location.origin) return;
	if (request.mode === 'navigate') {
		event.respondWith(page(request));
		return;
	}
	if (build.includes(url.pathname) || url.pathname === ENV || files.includes(url.pathname) || url.pathname.endsWith('.woff2')) {
		event.respondWith(
			caches.match(request).then(
				(hit) =>
					hit ??
					fetch(request).then((response) => {
						if (response.ok) caches.open(ASSETS).then((c) => c.put(request, response.clone()));
						return response;
					})
			)
		);
	}
});
