<script lang="ts">
	/**
	 * "Show a friend": a gospel presentation one step per screen, to hold up
	 * across a table. Steps sit side by side in a scroll-snap strip, so a swipe
	 * moves between them with no gesture code; the arrows and keys do the same.
	 */
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import type { Resource } from '$lib/share';

	let { resource }: { resource: Resource } = $props();

	let dialog = $state<HTMLDialogElement>();
	let strip = $state<HTMLElement>();
	let at = $state(0);
	const total = $derived(resource.sections.length);

	export function open() {
		at = 0;
		dialog?.showModal();
		strip?.scrollTo({ left: 0 });
	}
	function go(i: number) {
		if (!strip) return;
		const next = Math.max(0, Math.min(total - 1, i));
		strip.scrollTo({ left: next * strip.clientWidth, behavior: 'smooth' });
	}
	function onScroll() {
		if (strip) at = Math.round(strip.scrollLeft / strip.clientWidth);
	}
	function onKey(e: KeyboardEvent) {
		if (e.key === 'ArrowRight') go(at + 1);
		else if (e.key === 'ArrowLeft') go(at - 1);
	}
</script>

<dialog class="friend" bind:this={dialog} aria-label={m.friend_mode_label()} onkeydown={onKey}>
	<div class="friend-top">
		<span class="friend-count" aria-live="polite">{m.step_of({ n: at + 1, total })}</span>
		<button type="button" class="button ghost" onclick={() => dialog?.close()}>{m.friend_mode_close()}</button>
	</div>
	<div class="friend-strip" bind:this={strip} onscroll={onScroll}>
		{#each resource.sections as section, i (i)}
			<section class="friend-step" aria-roledescription="slide" aria-label={m.step_of({ n: i + 1, total })} inert={i !== at}>
				<span class="friend-num" aria-hidden="true">{i + 1}</span>
				<h2>{section.heading}</h2>
				{#each section.passages as passage (passage.ref)}
					<blockquote>
						<p>{passage.verses.map((v) => v.text).join(' ')}</p>
						<cite>{formatRef(passage.ref, getLocale())}</cite>
					</blockquote>
				{/each}
			</section>
		{/each}
	</div>
	<div class="friend-nav">
		<button type="button" class="button ghost" disabled={at === 0} onclick={() => go(at - 1)} aria-label={m.friend_mode_prev()}><span class="flip">←</span></button>
		<div class="friend-dots" aria-hidden="true">
			{#each resource.sections as _, i (i)}<span class:on={i === at}></span>{/each}
		</div>
		<button type="button" class="button" disabled={at === total - 1} onclick={() => go(at + 1)} aria-label={m.friend_mode_next()}><span class="flip">→</span></button>
	</div>
	<p class="friend-hint">{m.friend_mode_hint()}</p>
</dialog>

<style>
	.friend {
		width: 100vw;
		max-width: 100vw;
		height: 100dvh;
		max-height: 100dvh;
		margin: 0;
		padding: 0;
		border: 0;
		background: var(--color-bg);
		color: var(--color-text);
	}
	.friend[open] {
		display: flex;
		flex-direction: column;
	}
	.friend-top {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: calc(12px + env(safe-area-inset-top, 0px)) 16px 12px;
	}
	.friend-count {
		font-weight: 600;
		color: var(--color-muted);
	}
	.friend-strip {
		display: flex;
		flex: 1;
		overflow-x: auto;
		scroll-snap-type: x mandatory;
		scrollbar-width: none;
		overscroll-behavior-x: contain;
	}
	.friend-strip::-webkit-scrollbar {
		display: none;
	}
	.friend-step {
		display: flex;
		flex: 0 0 100%;
		flex-direction: column;
		justify-content: center;
		gap: 1.25rem;
		max-width: 100%;
		padding: 16px 28px;
		overflow-y: auto;
		scroll-snap-align: start;
	}
	.friend-step > * {
		width: 100%;
		max-width: 38rem;
		margin-inline: auto;
	}
	.friend-num {
		display: grid;
		place-items: center;
		width: 2.75rem !important;
		height: 2.75rem;
		margin-inline: max(0px, calc((100% - 38rem) / 2)) 0;
		border-radius: 999px;
		background: var(--color-accent);
		color: var(--color-accent-contrast);
		font-weight: 700;
		font-size: 1.25rem;
	}
	.friend-step h2 {
		margin: 0;
		font-family: var(--font-display);
		font-size: clamp(1.75rem, 7vw, 2.75rem);
		line-height: 1.15;
	}
	.friend-step blockquote {
		margin: 0;
	}
	.friend-step blockquote p {
		margin: 0;
		font-family: var(--font-serif);
		font-size: clamp(1.3rem, 5vw, 1.75rem);
		line-height: 1.5;
	}
	.friend-step cite {
		display: block;
		margin-top: 0.75rem;
		font-style: normal;
		font-weight: 600;
		color: var(--color-accent);
	}
	.friend-nav {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		padding: 12px 16px 4px;
	}
	.friend-nav .button {
		min-width: 64px;
		justify-content: center;
		font-size: 1.25rem;
	}
	.friend-nav .button:disabled {
		opacity: 0.4;
	}
	.friend-dots {
		display: flex;
		gap: 6px;
	}
	.friend-dots span {
		width: 8px;
		height: 8px;
		border-radius: 999px;
		background: var(--color-line-strong);
		opacity: 0.45;
	}
	.friend-dots span.on {
		background: var(--color-accent);
		opacity: 1;
	}
	.friend-hint {
		margin: 0;
		padding: 0 16px calc(14px + env(safe-area-inset-bottom, 0px));
		text-align: center;
		font-size: 0.8rem;
		color: var(--color-muted);
	}
</style>
