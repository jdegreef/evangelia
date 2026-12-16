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
	// On touch screens a tap on a verse opens it in a sheet instead of leaving the site.
	let sheet = $state<{ ref: string; text: string | null; href: string } | null>(null);
	let sheetEl = $state<HTMLDialogElement>();
	$effect(() => {
		if (sheet && sheetEl && !sheetEl.open) sheetEl.showModal();
	});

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
		// Previews where a pointer can hover; on touch a tap opens the verse sheet.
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
		const tap = (e: MouseEvent) => {
			if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
			const a = linkOf(e.target);
			const ref = a && refFromOwbUrl(a.href);
			if (!a || !ref) return;
			e.preventDefault();
			shown = null;
			sheet = { ref, text: null, href: a.href };
			text(ref).then((t) => {
				if (sheet?.ref === ref) sheet = { ...sheet, text: t ?? '' };
			});
		};
		if (hover) {
			document.addEventListener('mouseover', over);
			document.addEventListener('mouseout', out);
			document.addEventListener('focusin', over);
			document.addEventListener('focusout', out);
		} else {
			document.addEventListener('click', tap);
		}
		document.addEventListener('keydown', key);
		return () => {
			document.removeEventListener('click', tap);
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

{#if sheet}
	<dialog
		class="verse-sheet"
		bind:this={sheetEl}
		aria-labelledby="verse-sheet-ref"
		onclose={() => (sheet = null)}
		onclick={(e) => e.target === e.currentTarget && sheetEl?.close()}
	>
		<div class="verse-sheet-body">
			<h2 id="verse-sheet-ref">{formatRef(sheet.ref, getLocale())}</h2>
			<p>{sheet.text === null ? '…' : sheet.text || m.verse_preview_missing()}</p>
			<small>Open Word Bible</small>
			<div class="verse-sheet-actions">
				<a class="button" href={sheet.href} target="_blank" rel="noopener">{m.verse_sheet_open()}</a>
				<button type="button" class="button ghost" onclick={() => sheetEl?.close()}>{m.verse_sheet_close()}</button>
			</div>
		</div>
	</dialog>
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
	.verse-sheet {
		width: 100%;
		max-width: 100%;
		max-height: 80vh;
		margin: auto 0 0;
		padding: 0;
		border: 0;
		border-radius: var(--radius-card) var(--radius-card) 0 0;
		background: var(--surface);
		color: var(--text);
	}
	.verse-sheet::backdrop {
		background: rgb(20 16 12 / 0.45);
	}
	.verse-sheet-body {
		padding: 22px 20px calc(18px + env(safe-area-inset-bottom, 0px));
	}
	.verse-sheet h2 {
		margin: 0 0 8px;
		font-family: var(--font-sans);
		font-size: 0.9375rem;
		font-weight: 700;
		color: var(--accent);
	}
	.verse-sheet p {
		margin: 0;
		font-family: var(--font-serif);
		font-size: 1.125rem;
		line-height: 1.6;
	}
	.verse-sheet small {
		display: block;
		margin-top: 8px;
		font-size: 0.75rem;
		color: var(--muted);
	}
	.verse-sheet-actions {
		display: flex;
		flex-direction: column;
		gap: 8px;
		margin-top: 18px;
	}
	.verse-sheet-actions > * {
		justify-content: center;
		text-align: center;
	}
	.verse-pop small {
		display: block;
		margin-top: 6px;
		font-family: var(--font-sans);
		font-size: 0.75rem;
		color: var(--muted);
	}
</style>
