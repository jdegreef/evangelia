/**
 * Keeping pages for offline and installing the app (src/service-worker.ts).
 * A kept course or plan is in the "kept" cache, which the worker never trims.
 */

const KEPT = 'kept';

export const offlineSupported = () => typeof window !== 'undefined' && 'caches' in window && 'serviceWorker' in navigator;

/** Fetch the pages into the kept cache. Resolves to false when any failed. */
export async function keepOffline(paths: string[]): Promise<boolean> {
	if (!offlineSupported()) return false;
	const cache = await caches.open(KEPT);
	const results = await Promise.allSettled(
		paths.map(async (path) => {
			const response = await fetch(path, { credentials: 'same-origin' });
			if (!response.ok) throw new Error(String(response.status));
			await cache.put(new URL(path, location.origin).href, response);
		})
	);
	return results.every((r) => r.status === 'fulfilled');
}

/** Whether every one of the pages is kept. */
export async function isKept(paths: string[]): Promise<boolean> {
	if (!offlineSupported() || !paths.length) return false;
	const cache = await caches.open(KEPT);
	const found = await Promise.all(paths.map((p) => cache.match(new URL(p, location.origin).href)));
	return found.every(Boolean);
}

export async function forget(paths: string[]): Promise<void> {
	if (!offlineSupported()) return;
	const cache = await caches.open(KEPT);
	await Promise.all(paths.map((p) => cache.delete(new URL(p, location.origin).href)));
}

/** The browser's install prompt, kept when it fires so a button can show it later. */
interface InstallPrompt extends Event {
	prompt(): Promise<void>;
	userChoice: Promise<{ outcome: 'accepted' | 'dismissed' }>;
}

export const install = $state<{ prompt: InstallPrompt | null }>({ prompt: null });
