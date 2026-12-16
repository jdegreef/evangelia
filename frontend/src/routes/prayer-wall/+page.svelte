<script lang="ts">
	/**
	 * The prayer wall: readers ask for prayer and others pray. Requests are read
	 * by an editor before they appear (backend prayer app), and the wall is
	 * loaded in the browser, so it is always current without a rebuild.
	 */
	import { onMount } from 'svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { postJson } from '$lib/api';
	import { API_BASE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatDate } from '$lib/wall';

	type Row = { id: number; first_name: string; text: string; answered: boolean; answer: string; prayed: number; date: string };

	const KEY = 'evangelia:prayed';
	let rows = $state<Row[] | null>(null);
	let failed = $state(false);
	let prayed = $state<number[]>([]);
	let firstName = $state('');
	let text = $state('');
	let email = $state('');
	let website = $state('');
	let phase = $state<'idle' | 'sending' | 'sent' | 'error'>('idle');
	const id = $props.id();
	// On a phone the two halves are tabs: pray for others first, or ask.
	let tab = $state<'pray' | 'ask'>('pray');

	onMount(async () => {
		try {
			prayed = JSON.parse(localStorage.getItem(KEY) ?? '[]');
		} catch {
			prayed = [];
		}
		try {
			const response = await fetch(`${API_BASE_URL}/api/prayer/?language=${getLocale()}`);
			if (!response.ok) throw new Error(String(response.status));
			rows = (await response.json()).results;
			if (!rows?.length) tab = 'ask';
		} catch {
			failed = true;
		}
	});

	async function pray(row: Row) {
		if (prayed.includes(row.id)) return;
		prayed = [...prayed, row.id];
		localStorage.setItem(KEY, JSON.stringify(prayed.slice(-500)));
		row.prayed += 1;
		await fetch(`${API_BASE_URL}/api/prayer/${row.id}/prayed/`, { method: 'POST' }).catch(() => {});
	}

	async function send(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const result = await postJson('prayer/', { language: getLocale(), first_name: firstName, text, email, website });
		if (result.status === 201) {
			phase = 'sent';
			text = '';
		} else phase = 'error';
	}
</script>

<Seo title={m.wall_title()} description={m.wall_intro()} />

<PageHead title={m.wall_title()} dek={m.wall_intro()} eyebrow={m.nav_share()} />

<div class="wall-tabs pill-row" role="tablist" aria-label={m.wall_title()}>
	<button type="button" class="pill" role="tab" aria-selected={tab === 'pray'} aria-controls={`${id}-wall-panel`} onclick={() => (tab = 'pray')}
		>{m.wall_list_title()}</button
	>
	<button type="button" class="pill" role="tab" aria-selected={tab === 'ask'} aria-controls={`${id}-ask-panel`} onclick={() => (tab = 'ask')}
		>{m.wall_ask_title()}</button
	>
</div>

<div class="wall-layout">
	<section class="card ask" class:tab-hidden={tab !== 'ask'} id={`${id}-ask-panel`} aria-labelledby={`${id}-ask`}>
		<h2 id={`${id}-ask`} class="font-display text-h3">{m.wall_ask_title()}</h2>
		{#if phase === 'sent'}
			<p class="mt-3" role="status">{m.wall_ask_thanks()}</p>
		{:else}
			<p class="text-small text-muted mt-1">{m.wall_ask_intro()}</p>
			<form class="mt-4 grid gap-3" onsubmit={send}>
				<label class="wall-field">
					<span>{m.wall_ask_name()}</span>
					<input class="field" bind:value={firstName} maxlength="40" autocomplete="given-name" />
				</label>
				<label class="wall-field">
					<span>{m.wall_ask_text()}</span>
					<textarea class="field" bind:value={text} required minlength="5" maxlength="600" rows="4"></textarea>
				</label>
				<label class="wall-field">
					<span>{m.wall_ask_email()}</span>
					<input class="field" type="email" bind:value={email} autocomplete="email" />
					<small class="text-muted">{m.wall_ask_email_help()}</small>
				</label>
				<label class="hp" aria-hidden="true">
					Website <input tabindex="-1" autocomplete="off" bind:value={website} />
				</label>
				{#if phase === 'error'}<p class="text-small" role="alert">{m.wall_ask_error()}</p>{/if}
				<div><button class="button" disabled={phase === 'sending'}>{m.wall_ask_send()}</button></div>
			</form>
		{/if}
	</section>

	<section class:tab-hidden={tab !== 'pray'} id={`${id}-wall-panel`} aria-labelledby={`${id}-wall`}>
		<h2 id={`${id}-wall`} class="font-display text-h3">{m.wall_list_title()}</h2>
		{#if failed}
			<p class="text-muted mt-3">{m.wall_offline()}</p>
		{:else if rows === null}
			<p class="text-muted mt-3">{m.wall_loading()}</p>
		{:else if rows.length === 0}
			<p class="text-muted mt-3">{m.wall_empty()}</p>
		{:else}
			<ul class="wall-list">
				{#each rows as row (row.id)}
					<li class="card wall-item" class:answered={row.answered}>
						<p class="wall-who text-small text-muted">
							{row.first_name || m.wall_someone()} · {formatDate(row.date, getLocale())}
							{#if row.answered}<span class="pill">{m.wall_answered()}</span>{/if}
						</p>
						<p class="wall-text">{row.text}</p>
						{#if row.answered && row.answer}
							<p class="wall-answer"><strong>{m.wall_answer_label()}</strong> {row.answer}</p>
						{/if}
						<div class="wall-actions">
							<button
								type="button"
								class="pill"
								aria-pressed={prayed.includes(row.id)}
								onclick={() => pray(row)}
							>
								{prayed.includes(row.id) ? m.wall_prayed_done() : m.wall_pray()}
							</button>
							{#if row.prayed}
								<span class="text-small text-muted">{m.wall_prayed_count({ count: row.prayed })}</span>
							{/if}
						</div>
					</li>
				{/each}
			</ul>
		{/if}
		<p class="mt-6 text-small">
			<a href={localizeHref('/prayer/')}>{m.wall_own_list()}</a>
		</p>
	</section>
</div>

<style>
	.wall-tabs {
		display: none;
	}
	@media (max-width: 767.98px) {
		.wall-tabs {
			display: flex;
			gap: 8px;
			margin-bottom: 1.25rem;
		}
		.wall-tabs [aria-selected='true'] {
			border-color: var(--color-accent);
			background: var(--color-accent);
			color: var(--color-accent-contrast);
		}
		.tab-hidden {
			display: none;
		}
	}
	.wall-layout {
		display: grid;
		gap: 2rem;
		margin-top: 1.5rem;
	}
	@media (min-width: 900px) {
		/* The requests lead; asking sits beside them. */
		.wall-layout {
			grid-template-columns: 1fr 22rem;
			align-items: start;
		}
		.ask {
			order: 2;
		}
		.ask {
			align-self: start;
			position: sticky;
			top: 5rem;
		}
	}
	.wall-field {
		display: grid;
		gap: 0.25rem;
	}
	.hp {
		position: absolute;
		left: -9999px;
	}
	.wall-list {
		display: grid;
		gap: 1rem;
		margin-top: 1rem;
	}
	.wall-who {
		display: flex;
		gap: 0.5rem;
		align-items: center;
		flex-wrap: wrap;
	}
	.wall-text {
		margin-top: 0.5rem;
		white-space: pre-line;
	}
	.wall-answer {
		margin-top: 0.75rem;
		padding-inline-start: 0.75rem;
		border-inline-start: 3px solid var(--accent);
	}
	.wall-actions {
		display: flex;
		gap: 0.75rem;
		align-items: center;
		margin-top: 0.75rem;
	}
	.wall-actions button[aria-pressed='true'] {
		background: var(--accent);
		color: var(--accent-contrast);
		border-color: var(--accent);
	}
</style>
