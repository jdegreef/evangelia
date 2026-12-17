<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import {
		addName,
		loadPrayer,
		NAME_MAX,
		NOTE_MAX,
		prayer,
		reminderIcs,
		removeName,
		toggleAnswered,
		type Rhythm
	} from '$lib/prayer.svelte';
	import { formatRef, owbUrl } from '$lib/scripture';
	import { localIso } from '$lib/together';

	let { data } = $props();
	let name = $state('');
	let note = $state('');
	let time = $state('07:30');
	let rhythm = $state<Rhythm>('daily');
	const id = $props.id();
	onMount(loadPrayer);

	const praying = $derived(prayer.names.filter((p) => !p.answered));
	const answered = $derived(prayer.names.filter((p) => p.answered));

	function add(event: SubmitEvent) {
		event.preventDefault();
		addName(name, note);
		name = '';
		note = '';
	}

	function download() {
		const names = praying.map((p) => p.name);
		const url = SITE_URL + page.url.pathname;
		const text = reminderIcs({
			title: names.length ? m.prayer_reminder_title_names({ names: names.join(', ') }) : m.prayer_reminder_title(),
			description: `${m.prayer_reminder_text()}\n${url}`,
			url,
			start: localIso(new Date()),
			time,
			rhythm,
			uid: crypto.randomUUID(),
			stamp: new Date()
		});
		const blob = new Blob([text], { type: 'text/calendar;charset=utf-8' });
		const a = document.createElement('a');
		a.href = URL.createObjectURL(blob);
		a.download = 'evangelia-prayer.ics';
		a.click();
		setTimeout(() => URL.revokeObjectURL(a.href), 1000);
	}
</script>

<Seo title={m.prayer_title()} description={m.prayer_intro()} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.prayer_title()} dek={m.prayer_intro()} eyebrow={m.nav_share()} />

	<section class="panel" aria-labelledby={`${id}-list`}>
		<h2 id={`${id}-list`} class="panel-label">{m.prayer_my_list()}</h2>
		{#if prayer.loaded}
			{#if praying.length}
				<ul class="names">
					{#each praying as p (p.id)}
						<li>
							<span class="who">{p.name}</span>
							{#if p.note}<span class="text-small text-muted">{p.note}</span>{/if}
							<span class="acts">
								<button type="button" class="pill" onclick={() => toggleAnswered(p.id)}>{m.prayer_mark_answered()}</button>
								<button type="button" class="link-btn" onclick={() => removeName(p.id)}>{m.saved_remove()}</button>
							</span>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="text-muted">{m.prayer_empty()}</p>
			{/if}
			<form class="mt-4 grid gap-2" onsubmit={add}>
				<div class="field-row">
					<label class="sr-only" for={`${id}-name`}>{m.prayer_name()}</label>
					<input id={`${id}-name`} class="field" required maxlength={NAME_MAX} placeholder={m.prayer_name()} bind:value={name} />
					<label class="sr-only" for={`${id}-note`}>{m.prayer_note()}</label>
					<input id={`${id}-note`} class="field" maxlength={NOTE_MAX} placeholder={m.prayer_note()} bind:value={note} />
					<button type="submit" class="button">{m.prayer_add()}</button>
				</div>
				<p class="text-small text-muted">{m.prayer_private()}</p>
			</form>
		{/if}
	</section>

	<section class="mt-10" aria-labelledby={`${id}-what`}>
		<h2 id={`${id}-what`} class="font-display text-h2">{m.prayer_what()}</h2>
		<p class="mt-2">{m.prayer_what_intro()}</p>
		{#each data.passages as passage (passage.ref)}
			<blockquote class="passage">
				{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
				<cite><a href={owbUrl(passage.ref, getLocale())}>{formatRef(passage.ref, getLocale())}</a></cite>
			</blockquote>
		{/each}
		{#if data.passages.length}<p class="text-small text-muted">{m.scripture_credit()}</p>{/if}
	</section>

	<section class="panel mt-10" aria-labelledby={`${id}-remind`}>
		<h2 id={`${id}-remind`} class="panel-label">{m.prayer_remind()}</h2>
		<p class="text-small text-muted">{m.prayer_remind_intro()}</p>
		<div class="field-row mt-3">
			<label class="remind-field">
				<span>{m.prayer_time()}</span>
				<input class="field" type="time" bind:value={time} />
			</label>
			<label class="remind-field">
				<span>{m.prayer_how_often()}</span>
				<select class="field" bind:value={rhythm}>
					<option value="daily">{m.together_daily()}</option>
					<option value="weekly">{m.together_weekly()}</option>
				</select>
			</label>
		</div>
		<button type="button" class="button mt-4" onclick={download}>{m.prayer_add_calendar()}</button>
	</section>

	{#if answered.length}
		<section class="mt-10" aria-labelledby={`${id}-answered`}>
			<h2 id={`${id}-answered`} class="font-display text-h2">{m.prayer_answered()}</h2>
			<ul class="names mt-3">
				{#each answered as p (p.id)}
					<li>
						<span class="who">✓ {p.name}</span>
						<span class="acts">
							<button type="button" class="link-btn" onclick={() => toggleAnswered(p.id)}>{m.prayer_unmark()}</button>
						</span>
					</li>
				{/each}
			</ul>
			<p class="mt-4">{m.prayer_share_story()}</p>
			<a class="button mt-3" href={localizeHref('/testimonies/share/')}>{m.story_cta_button()}</a>
		</section>
	{/if}
	<p class="mt-8"><a href={localizeHref('/prayer-wall/')}>{m.wall_title()} <span class="flip">→</span></a> {m.wall_link_text()}</p>
</div>

<style>
	.names {
		display: grid;
		gap: 0.5rem;
		list-style: none;
		padding: 0;
		margin: 0;
	}
	.names li {
		display: flex;
		flex-wrap: wrap;
		gap: 0.25rem 0.75rem;
		align-items: center;
		padding: 0.5rem 0;
		border-bottom: 1px solid var(--line);
	}
	.who {
		font-weight: 600;
	}
	.acts {
		display: flex;
		gap: 0.5rem;
		align-items: center;
		margin-inline-start: auto;
	}
	.link-btn {
		padding: 0;
		font: inherit;
		font-size: 0.875rem;
		color: var(--muted);
		text-decoration: underline;
		background: none;
		border: 0;
		cursor: pointer;
	}
	.remind-field {
		display: grid;
		gap: 0.25rem;
		flex: 1 1 10rem;
		font-size: 0.875rem;
		font-weight: 600;
	}
</style>
