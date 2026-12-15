<script lang="ts">
	/**
	 * "Read together" ($lib/together): with no group in the address, a form
	 * that makes the group's link; with one, where the group is today. The
	 * page highlights `current` (bindable) and links each item as #item-N.
	 */
	import { onMount } from 'svelte';
	import { page } from '$app/state';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { whatsappUrl } from '$lib/share';
	import { currentDay, localIso, parseTogether, PACES, togetherUrl, type Pace, type Together } from '$lib/together';

	let {
		titles,
		defaultPace,
		unit,
		current = $bindable(0)
	}: {
		/** Each day's or lesson's title, in order. */
		titles: string[];
		defaultPace: Pace;
		unit: 'day' | 'lesson';
		current?: number;
	} = $props();

	let group = $state<Together | null>(null);
	let start = $state('');
	let pace = $state<Pace>('daily');
	let copied = $state(false);
	const id = $props.id();

	onMount(() => {
		pace = defaultPace;
		start = localIso(new Date());
		group = parseTogether(new URLSearchParams(location.search), defaultPace);
		if (group) current = currentDay(group, localIso(new Date()), titles.length);
	});

	const link = $derived(start ? togetherUrl(page.url.href, { start, pace }) : '');
	const paces: Record<Pace, () => string> = {
		daily: m.together_daily,
		weekdays: m.together_weekdays,
		weekly: m.together_weekly
	};
	const label = (n: number) => (unit === 'day' ? m.plan_day({ day: n }) : m.together_lesson({ number: n }));
	const date = (iso: string) =>
		new Date(iso + 'T12:00:00').toLocaleDateString(getLocale(), { weekday: 'long', day: 'numeric', month: 'long' });

	async function copy() {
		await navigator.clipboard.writeText(link);
		copied = true;
		setTimeout(() => (copied = false), 2000);
	}
</script>

{#if group}
	<section class="panel together no-print" aria-labelledby={`${id}-h`}>
		<h2 id={`${id}-h`} class="panel-label">{m.together_title()}</h2>
		{#if current === 0}
			<p>{m.together_starts({ date: date(group.start) })}</p>
		{:else if current > titles.length}
			<p>{m.together_finished()}</p>
		{:else}
			<p class="text-small text-muted">{m.together_since({ date: date(group.start), pace: paces[group.pace]() })}</p>
			<p class="mt-1 font-semibold">{m.together_today()}</p>
			<a class="button mt-3" href={`#item-${current}`}>{label(current)}: {titles[current - 1]} ↓</a>
		{/if}
	</section>
{:else}
	<details class="together-make no-print">
		<summary>{m.together_make()}</summary>
		<p class="text-small text-muted mt-2">{m.together_make_intro()}</p>
		<div class="field-row mt-3">
			<label class="together-field">
				<span>{m.together_start()}</span>
				<input class="field" type="date" bind:value={start} />
			</label>
			<label class="together-field">
				<span>{m.together_pace()}</span>
				<select class="field" bind:value={pace}>
					{#each PACES as p (p)}<option value={p}>{paces[p]()}</option>{/each}
				</select>
			</label>
		</div>
		{#if link}
			<div class="mt-3 flex flex-wrap gap-2">
				<a class="pill" href={whatsappUrl(m.together_message(), link)} target="_blank" rel="noopener">WhatsApp</a>
				<button type="button" class="pill" onclick={copy}>{copied ? m.share_copied() : m.share_copy()}</button>
				<a class="pill" href={link}>{m.together_open()}</a>
			</div>
		{/if}
	</details>
{/if}

<style>
	.together {
		border-color: var(--accent-soft-border);
		background: var(--accent-soft);
	}
	.together-make {
		margin-top: 1rem;
		padding: 0.75rem 1rem;
		border: 1px solid var(--line);
		border-radius: var(--radius-card);
		background: var(--surface);
	}
	.together-make summary {
		cursor: pointer;
		font-weight: 600;
		color: var(--accent);
	}
	.together-field {
		display: grid;
		gap: 0.25rem;
		flex: 1 1 12rem;
		font-size: 0.875rem;
		font-weight: 600;
	}
</style>
