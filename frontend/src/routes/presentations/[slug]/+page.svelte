<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { renderMarkdown } from '$lib/markdown';
	import { pptxUrl } from '$lib/learn';
	import { slideForKey } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	const deck = $derived(data.presentation);
	const slides = $derived(deck.slides);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const md = (text: string) => renderMarkdown(text, getLocale(), localizeHref);

	let index = $state(0);
	let showNotes = $state(false);
	let stage = $state<HTMLElement>();
	const slide = $derived(slides[index]);

	function onkeydown(event: KeyboardEvent) {
		const target = event.target as HTMLElement | null;
		if (target && ['INPUT', 'TEXTAREA', 'BUTTON', 'A'].includes(target.tagName) && event.key === ' ') return;
		const next = slideForKey(event.key, index, slides.length);
		if (next !== null) {
			index = next;
			event.preventDefault();
		}
	}
</script>

<Seo title={deck.title} description={deck.summary} type="article" />
<svelte:head>
	<style>
	.slide-body {
		font-size: clamp(1.2rem, 2.2vw, 1.75rem);
	}
		@media print {
			@page {
				size: landscape;
				margin: 1cm;
			}
		}
	</style>
</svelte:head>

<svelte:window {onkeydown} />

<div class="no-print">
	<header class="page-head">
		<p class="eyebrow"><a href={localizeHref('/presentations/')}>{m.presentations_title()}</a></p>
		<h1>{deck.title}</h1>
		{#if deck.summary}<p class="dek">{deck.summary}</p>{/if}
	</header>
	<div class="actions">
		<a class="button" href={pptxUrl(deck.slug, getLocale())} download
			>{m.presentation_download()}</a
		>
		<button class="button ghost" onclick={() => stage?.requestFullscreen?.()}
			>{m.presentation_present()}</button
		>
		<button class="button ghost" onclick={() => window.print()}>{m.presentation_print()}</button>
		<button class="button ghost" onclick={() => (showNotes = !showNotes)}
			>{showNotes ? m.presentation_notes_hide() : m.presentation_notes_show()}</button
		>
	</div>

	{#if slide}
		<section
			bind:this={stage}
			class="slide-stage panel mt-6 flex aspect-video flex-col justify-center p-8 sm:p-14"
			aria-roledescription="slide"
			aria-label={m.presentation_slide_of({ number: index + 1, count: slides.length })}
		>
			<h2 class="text-3xl text-accent sm:text-5xl">{slide.title}</h2>
			<div class="slide-body reading mt-6 max-w-none text-xl sm:text-2xl">{@html md(slide.body)}</div>
		</section>
		<div class="mt-4 flex items-center justify-between">
			<button class="button ghost disabled:opacity-40" disabled={index === 0} onclick={() => index--}
				><span class="flip">←</span> {m.presentation_previous()}</button
			>
			<span class="text-small text-muted">{m.presentation_slide_of({ number: index + 1, count: slides.length })}</span>
			<button
				class="button ghost disabled:opacity-40"
				disabled={index === slides.length - 1}
				onclick={() => index++}>{m.presentation_next()} <span class="flip">→</span></button
			>
		</div>
		{#if showNotes && slide.notes}
			<aside class="mt-4 panel bg-surface-2">
				<h3 class="mb-1 text-small font-semibold">{m.presentation_notes()}</h3>
				<div class="reading">{@html md(slide.notes)}</div>
			</aside>
		{/if}
	{/if}
</div>

<!-- Every slide, one per page, for printing or saving as PDF. -->
<div class="print-only">
	{#each slides as s, i (i)}
		<section class="print-slide">
			<h2 class="text-4xl text-accent">{s.title}</h2>
			<div class="reading mt-6 max-w-none text-2xl">{@html md(s.body)}</div>
		</section>
	{/each}
</div>

<style>
	.slide-stage:fullscreen {
		border-radius: 0;
		padding: 6vw;
	}
	.slide-stage:fullscreen h2 {
		font-size: 4.5vw;
	}
	.slide-stage:fullscreen .slide-body {
		font-size: 2.6vw;
	}
	.print-only {
		display: none;
	}
	@media print {
		.print-only {
			display: block;
		}
		.print-slide {
			break-after: page;
			padding: 2cm;
		}
	}
</style>
