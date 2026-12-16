<script lang="ts">
	/**
	 * "Ask a question": a reader's question goes privately to the editors
	 * (POST /api/apologetics/ask/). The best are answered in the Questions hub,
	 * marked "A reader asked", and the reader can be emailed the answer.
	 */
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { postJson } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let form = $state({ question: '', context: '', name: '', email: '', may_publish: true, website: '' });
	let phase = $state<'idle' | 'sending' | 'sent' | 'error'>('idle');

	async function send(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const result = await postJson('apologetics/ask/', { ...form, language: getLocale() });
		phase = result.status === 201 ? 'sent' : 'error';
	}

	function again() {
		form = { ...form, question: '', context: '' };
		phase = 'idle';
	}
</script>

<Seo title={m.ask_title()} description={m.ask_intro()} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.ask_title()} dek={m.ask_intro()} />

	{#if phase === 'sent'}
		<div class="panel" role="status">
			<p>{m.ask_thanks()}</p>
			<p class="mt-4 flex flex-wrap gap-2">
				<a class="button" href={localizeHref('/questions/')}>{m.ask_browse()}</a>
				<button type="button" class="button ghost" onclick={again}>{m.ask_another()}</button>
			</p>
		</div>
	{:else}
		<form class="ask-form" onsubmit={send}>
			<label>
				<span>{m.ask_question()}</span>
				<textarea class="field" rows="4" required minlength="8" maxlength="2000" bind:value={form.question}></textarea>
			</label>
			<label>
				<span>{m.ask_context()}</span>
				<small>{m.ask_context_help()}</small>
				<textarea class="field" rows="4" maxlength="2000" bind:value={form.context}></textarea>
			</label>
			<div class="grid gap-5 sm:grid-cols-2">
				<label><span>{m.ask_name()}</span><input class="field" autocomplete="given-name" maxlength="120" bind:value={form.name} /></label>
				<label
					><span>{m.ask_email()}</span><input class="field" type="email" autocomplete="email" maxlength="254" bind:value={form.email} /></label
				>
			</div>
			<p class="help">{m.ask_email_help()}</p>
			<label class="check"><input type="checkbox" bind:checked={form.may_publish} /> {m.ask_may_publish()}</label>
			<!-- Left empty by people; bots fill it in. -->
			<label class="sr-only" aria-hidden="true">Website<input tabindex="-1" autocomplete="off" bind:value={form.website} /></label>

			{#if phase === 'error'}<p class="text-accent" role="alert">{m.ask_error()}</p>{/if}
			<button class="button" disabled={phase === 'sending'}>{phase === 'sending' ? m.form_sending() : m.ask_send()}</button>
		</form>

		<aside class="panel mt-10">
			<h2 class="panel-label">{m.ask_how_title()}</h2>
			<ol class="steps">
				<li>{m.ask_how_1()}</li>
				<li>{m.ask_how_2()}</li>
				<li>{m.ask_how_3()}</li>
			</ol>
		</aside>
	{/if}
</div>

<style>
	.ask-form {
		display: grid;
		gap: 1.25rem;
	}
	.ask-form label:not(.check) {
		display: grid;
		gap: 0.25rem;
		font-weight: 600;
		font-size: 0.875rem;
	}
	.ask-form small,
	.help {
		font-weight: 400;
		font-size: 0.875rem;
		color: var(--muted);
	}
	.help {
		margin-top: -0.75rem;
	}
	.check {
		display: flex;
		gap: 0.5rem;
	}
	.steps {
		margin: 0.5rem 0 0;
		padding-inline-start: 1.25rem;
		list-style: decimal;
		display: grid;
		gap: 0.5rem;
	}
</style>
