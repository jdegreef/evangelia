/**
 * Gentle motion: cards, tiles and set-apart verses fade up a little as they
 * come into view. Only when the reader has not asked for reduced motion, and
 * only when the reader has not turned motion off in the Aa panel,
 * and only once the page's script runs, so prerendered pages never hide anything.
 */
const SELECTOR = '.card, .tile, .verse-art, .cover-item, .block-head';

let observer: IntersectionObserver | null = null;

export function watchReveals(root: ParentNode = document): void {
	if (typeof window === 'undefined' || !('IntersectionObserver' in window)) return;
	if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
	// The reader's own choice in the Aa panel ($lib/appearance).
	if (document.documentElement.dataset.motion === 'reduce') return;
	document.documentElement.classList.add('motion');
	observer ??= new IntersectionObserver(
		(entries) => {
			for (const entry of entries) {
				if (!entry.isIntersecting) continue;
				entry.target.classList.add('in');
				observer?.unobserve(entry.target);
			}
		},
		// Start a little before a block scrolls into view, so it has finished
		// arriving by the time it is read and never sits blank on screen.
		{ rootMargin: '0px 0px 25% 0px' }
	);
	const fold = window.innerHeight;
	for (const el of root.querySelectorAll<HTMLElement>(SELECTOR)) {
		if (el.dataset.reveal) continue;
		// A phone line someone needs now (/help/) never waits to appear.
		if (el.closest('[data-no-reveal]')) continue;
		el.dataset.reveal = '';
		// What is already on screen shows at once; only what lies below waits.
		if (el.getBoundingClientRect().top < fold) el.classList.add('in');
		else observer.observe(el);
	}
}
