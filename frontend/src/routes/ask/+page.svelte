<script lang="ts">
	/**
	 * Ask Evangelia: a question answered from the site's own pages and the Open
	 * Word Bible, with numbered links to its sources (the API's ask app,
	 * docs/ask.md). The page is prerendered like the rest of the site, but the
	 * form shows only once the API says the assistant is on. `?q=` asks at once,
	 * for links from search.
	 */
	import { onMount } from 'svelte';
	import HelpNow from '$lib/components/HelpNow.svelte';
	import { soundsLikeCrisis } from '$lib/crisis';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { ask, askEnabled, renderAnswer, sourceHref, type AskAnswer, type AskError } from '$lib/ask';
	import { openSearch } from '$lib/searchUi.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';

	type Turn = { question: string; result: AskAnswer | AskError | null };

	let enabled = $state<boolean | null>(null);
	let question = $state('');
	let turns = $state<Turn[]>([]);
	let input = $state<HTMLTextAreaElement>();
	const busy = $derived(turns.length > 0 && turns[0].result === null);
	const examples = [m.assistant_example_1, m.assistant_example_2, m.assistant_example_3];

	onMount(async () => {
		enabled = await askEnabled();
		const q = new URLSearchParams(location.search).get('q')?.trim();
		if (enabled && q) submit(q);
	});

	async function submit(text = question) {
		text = text.trim();
		if (busy || text.length < 3) return;
		question = '';
		turns = [{ question: text, result: null }, ...turns];
		const result = await ask(text, getLocale());
		turns[0].result = result;
		if (result === 'off') enabled = false;
	}

	function onsubmit(event: SubmitEvent) {
		event.preventDefault();
		submit();
	}

	function onkeydown(event: KeyboardEvent) {
		if (event.key === 'Enter' && !event.shiftKey) {
			event.preventDefault();
			submit();
		}
	}

	function problem(result: AskError): string {
		if (result === 'daily' || result === 'monthly') return m.assistant_limit();
		if (result === 'busy') return m.assistant_busy();
		if (result === 'bad') return m.assistant_too_short();
		if (result === 'off') return m.assistant_off();
		return m.assistant_error();
	}

	const html = (answer: AskAnswer) => renderAnswer(answer.answer, getLocale(), (href) => localizeHref(href));
</script>

<Seo title={m.assistant_title()} description={m.assistant_intro()} noindex />
<PageHead title={m.assistant_title()} dek={m.assistant_intro()} />

{#if enabled === false && turns.length === 0}
	<div class="panel ask-panel">
		<p>{m.assistant_off()}</p>
		<div class="ask-links">
			<button type="button" class="button" onclick={() => openSearch()}>{m.assistant_search()}</button>
			<a class="button ghost" href={localizeHref('/questions/')}>{m.assistant_browse_questions()}</a>
		</div>
	</div>
{:else if enabled}
	<form class="panel ask-panel" {onsubmit}>
		<label class="ask-label" for="ask-q">{m.assistant_label()}</label>
		<textarea
			id="ask-q"
			class="field"
			rows="3"
			maxlength="500"
			placeholder={m.assistant_placeholder()}
			bind:this={input}
			bind:value={question}
			{onkeydown}
		></textarea>
		<div class="ask-actions">
			<button type="submit" class="button" disabled={busy || question.trim().length < 3}>{m.assistant_button()}</button>
		</div>
		{#if turns.length === 0}
			<p class="ask-examples-label">{m.assistant_examples()}</p>
			<ul class="ask-examples">
				{#each examples as example (example)}
					<li><button type="button" class="pill" onclick={() => submit(example())}>{example()}</button></li>
				{/each}
			</ul>
		{/if}
		<p class="ask-note">{m.assistant_note()}</p>
	</form>

	{#each turns as turn, i (turns.length - i)}
		<article class="card ask-turn" aria-busy={turn.result === null}>
			<h2 class="ask-question">{turn.question}</h2>
			{#if soundsLikeCrisis(turn.question)}<HelpNow />{/if}
			{#if turn.result === null}
				<p class="ask-thinking" role="status">{m.assistant_thinking()}</p>
			{:else if typeof turn.result === 'string'}
				<p role="alert">{problem(turn.result)}</p>
			{:else if turn.result.outcome === 'no_sources'}
				<p>{m.assistant_no_sources()}</p>
				<div class="ask-links">
					<a class="button" href={localizeHref('/questions/ask/')}>{m.assistant_suggest()}</a>
					<a class="button ghost" href={localizeHref('/questions/')}>{m.assistant_browse_questions()}</a>
					<button type="button" class="button ghost" onclick={() => openSearch(turn.question)}>{m.assistant_search()}</button>
				</div>
			{:else if turn.result.outcome === 'declined'}
				<p>{m.assistant_declined()}</p>
			{:else}
				<div class="reading ask-answer">
					<!-- eslint-disable-next-line svelte/no-at-html-tags -- escaped and link-checked by the API and renderAnswer -->
					{@html html(turn.result)}
				</div>
				{#if turn.result.sources.length}
					<h3 class="ask-sources-head">{m.assistant_sources()}</h3>
					<ol class="ask-sources">
						{#each turn.result.sources as source (source.n)}
							<li value={source.n}>
								<a href={sourceHref(source, getLocale(), (href) => localizeHref(href))}>{source.ref ? formatRef(source.ref, getLocale()) : source.title}</a>
								{#if source.ref}<span class="ask-kind">{m.assistant_scripture()}</span>{/if}
							</li>
						{/each}
					</ol>
				{/if}
			{/if}
		</article>
		{#if i === 0 && turn.result !== null}
			<p class="ask-again"><button type="button" class="button ghost" onclick={() => input?.focus()}>{m.assistant_again()}</button></p>
		{/if}
	{/each}
{/if}

<style>
	.ask-panel {
		display: grid;
		gap: 0.75rem;
		max-width: 46rem;
	}
	.ask-label {
		font-weight: 600;
	}
	.ask-panel .field {
		width: 100%;
		resize: vertical;
	}
	.ask-actions,
	.ask-links {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
	}
	.ask-examples-label {
		margin: 0.5rem 0 0;
		font-size: 0.875rem;
		color: var(--muted);
	}
	.ask-examples {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.ask-examples .pill {
		text-align: start;
	}
	.ask-note {
		margin: 0;
		font-size: 0.8125rem;
		color: var(--muted);
	}
	.ask-turn {
		max-width: 46rem;
		margin-top: 1.5rem;
	}
	.ask-question {
		margin: 0 0 0.75rem;
		font-family: var(--font-display);
		font-size: 1.25rem;
	}
	.ask-thinking {
		color: var(--muted);
		animation: ask-pulse 1.6s ease-in-out infinite;
	}
	@keyframes ask-pulse {
		50% {
			opacity: 0.45;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.ask-thinking {
			animation: none;
		}
	}
	.ask-answer :global(sup.cite a) {
		padding: 0 0.15em;
		font-size: 0.75em;
		font-weight: 600;
		text-decoration: none;
	}
	.ask-sources-head {
		margin: 1.25rem 0 0.5rem;
		font-size: 0.875rem;
		font-weight: 600;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--muted);
	}
	.ask-sources {
		margin: 0;
		padding-inline-start: 1.5rem;
		font-size: 0.9375rem;
		list-style: decimal;
	}
	.ask-kind {
		margin-inline-start: 0.4rem;
		font-size: 0.8125rem;
		color: var(--muted);
	}
	.ask-again {
		max-width: 46rem;
		margin: 1rem 0 0;
	}
</style>
