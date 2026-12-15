<script lang="ts">
	/**
	 * Verse previews: point at (or focus) any link to a verse on Open Word
	 * Bible and its text shows in a small card, in the reader's language, as
	 * Open Word Bible's embed.js does for other sites. The text comes from
	 * Evangelia's own bundled Open Word Bible (the API's scripture/passage).
	 * Mounted once by the layout; it listens on the whole document.
	 */
	import { onMount } from 'svelte';
	import { apiGet } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef, refFromOwbUrl } from '$lib/scripture';
	import type { Passage } from '$lib/types';

	let shown = $state<{ ref: string; text: string | null; x: number; y: number; id: string } | null>(null);
	const cache = new Map<string, Promise<string | null>>();
	let hideTimer = 0;

	function text(ref: string) {
		if (!cache.has(ref)) {
			cache.set(
				ref,
				apiGet<Passage>(fetch, 'scripture/passage/', { ref }).then((p) =>
					p ? p.verses.map((v) => v.text).join(' ') : null
				)
			);
		}
		return cache.get(ref)!;
	}

	function linkOf(target: EventTarget | null): HTMLAnchorElement | null {
		const a = target instanceof Element ? target.closest('a[href]') : null;
		// A passage already shows its text beside its reference.
		return a instanceof HTMLAnchorElement && !a.closest('.verse-pop, .passage') ? a : null;
	}

	function show(a: HTMLAnchorElement) {
		const ref = refFromOwbUrl(a.href);
		if (!ref) return;
		clearTimeout(hideTimer);
		const box = a.getBoundingClientRect();
		const x = Math.max(8, Math.min(box.left + scrollX, scrollX + document.documentElement.clientWidth - 368));
		const id = 'verse-pop';
		shown = { ref, text: null, x, y: box.bottom + scrollY + 6, id };
		a.setAttribute('aria-describedby', id);
		text(ref).then((t) => {
			if (shown?.ref === ref) shown = { ...shown, text: t ?? '' };
		});
	}
	function hide(a?: HTMLAnchorElement | null) {
		a?.removeAttribute('aria-describedby');
		clearTimeout(hideTimer);
		hideTimer = window.setTimeout(() => (shown = null), 200);
	}

	onMount(() => {
		// Only where a pointer can hover; on touch a tap simply opens the verse.
		const hover = matchMedia('(hover: hover)').matches;
		const over = (e: Event) => {
			const a = linkOf(e.target);
			if (a) show(a);
		};
		const out = (e: Event) => {
			const a = linkOf(e.target);
			if (a && refFromOwbUrl(a.href)) hide(a);
		};
		const key = (e: KeyboardEvent) => e.key === 'Escape' && (shown = null);
		if (hover) {
			document.addEventListener('mouseover', over);
			document.addEventListener('mouseout', out);
		}
		document.addEventListener('focusin', over);
		document.addEventListener('focusout', out);
		document.addEventListener('keydown', key);
		return () => {
			document.removeEventListener('mouseover', over);
			document.removeEventListener('mouseout', out);
			document.removeEventListener('focusin', over);
			document.removeEventListener('focusout', out);
			document.removeEventListener('keydown', key);
		};
	});
</script>

{#if shown}
	<div
		id={shown.id}
		class="verse-pop"
		role="tooltip"
		style:left="{shown.x}px"
		style:top="{shown.y}px"
		onmouseenter={() => clearTimeout(hideTimer)}
		onmouseleave={() => hide()}
	>
		<b>{formatRef(shown.ref, getLocale())}</b>
		<span>{shown.text === null ? '…' : shown.text || m.verse_preview_missing()}</span>
		<small>Open Word Bible</small>
	</div>
{/if}

<style>
	.verse-pop {
		position: absolute;
		z-index: 60;
		max-width: min(360px, 90vw);
		padding: 10px 14px;
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
		background: var(--surface);
		color: var(--text);
		box-shadow: var(--shadow-pop);
		font-family: var(--font-serif);
		font-size: 1rem;
		line-height: 1.5;
	}
	.verse-pop b {
		display: block;
		margin-bottom: 2px;
		font-family: var(--font-sans);
		font-size: 0.875rem;
		color: var(--accent);
	}
	.verse-pop small {
		display: block;
		margin-top: 6px;
		font-family: var(--font-sans);
		font-size: 0.75rem;
		color: var(--muted);
	}
</style>
