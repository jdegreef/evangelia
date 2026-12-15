<script lang="ts">
	import { marked } from 'marked';
	import { pptxUrl } from '$lib/learn';
	import { slideForKey } from '$lib/learnHelpers';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { data } = $props();
	const deck = $derived(data.presentation);
	const slides = $derived(deck.slides);
	// Written by the site's editors in the admin, so the Markdown is trusted.
	const md = (text: string) => marked.parse(text, { async: false }) as string;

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

<svelte:head>
	<title>{deck.title} · {m.site_name()}</title>
	{#if deck.summary}<meta name="description" content={deck.summary} />{/if}
	<style>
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
	<h1 class="font-serif text-4xl font-semibold">{deck.title}</h1>
	{#if deck.summary}<p class="mt-2 max-w-3xl text-lg text-ink/80">{deck.summary}</p>{/if}
	<div class="mt-4 flex flex-wrap gap-3 text-sm">
		<a class="rounded-lg bg-accent px-4 py-2 text-white" href={pptxUrl(deck.slug, getLocale())} download
			>{m.presentation_download()}</a
		>
		<button class="rounded-lg border border-accent px-4 py-2 text-accent" onclick={() => stage?.requestFullscreen?.()}
			>{m.presentation_present()}</button
		>
		<button class="rounded-lg border border-ink/20 px-4 py-2" onclick={() => window.print()}>{m.presentation_print()}</button>
		<button class="rounded-lg border border-ink/20 px-4 py-2" onclick={() => (showNotes = !showNotes)}
			>{showNotes ? m.presentation_notes_hide() : m.presentation_notes_show()}</button
		>
	</div>

	{#if slide}
		<section
			bind:this={stage}
			class="slide-stage mt-6 flex aspect-video flex-col justify-center rounded-lg bg-white p-8 shadow-sm sm:p-14"
			aria-roledescription="slide"
			aria-label={m.presentation_slide_of({ number: index + 1, count: slides.length })}
		>
			<h2 class="font-serif text-3xl font-semibold text-accent sm:text-5xl">{slide.title}</h2>
			<div class="slide-body prose-body mt-6 text-xl sm:text-2xl">{@html md(slide.body)}</div>
		</section>
		<div class="mt-4 flex items-center justify-between">
			<button class="rounded-lg border border-ink/20 px-4 py-2 disabled:opacity-40" disabled={index === 0} onclick={() => index--}
				>← {m.presentation_previous()}</button
			>
			<span class="text-sm text-ink/60">{m.presentation_slide_of({ number: index + 1, count: slides.length })}</span>
			<button
				class="rounded-lg border border-ink/20 px-4 py-2 disabled:opacity-40"
				disabled={index === slides.length - 1}
				onclick={() => index++}>{m.presentation_next()} →</button
			>
		</div>
		{#if showNotes && slide.notes}
			<aside class="mt-4 rounded-lg bg-ink/5 p-4">
				<h3 class="mb-1 text-sm font-semibold">{m.presentation_notes()}</h3>
				<div class="prose-body">{@html md(slide.notes)}</div>
			</aside>
		{/if}
	{/if}
</div>

<!-- Every slide, one per page, for printing or saving as PDF. -->
<div class="print-only">
	{#each slides as s, i (i)}
		<section class="print-slide">
			<h2 class="font-serif text-4xl font-semibold text-accent">{s.title}</h2>
			<div class="prose-body mt-6 text-2xl">{@html md(s.body)}</div>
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
