<script lang="ts">
	import { onMount } from 'svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { SITE_URL } from '$lib/config';
	import { addDays, pick, postText } from '$lib/dailyPost';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { whatsappUrl } from '$lib/share';
	import { localIso } from '$lib/together';
	import { formatDate } from '$lib/dates';

	let { data } = $props();
	let today = $state('');
	let offset = $state(0);
	let copied = $state(false);
	onMount(() => (today = localIso(new Date())));

	const date = $derived(today ? addDays(today, offset) : '');
	const item = $derived(date ? pick(date, data.questions, data.testimonies) : null);
	const url = $derived(item ? SITE_URL + localizeHref(item.path) : '');
	const text = $derived(
		item
			? postText(
					item,
					url,
					item.kind === 'question' ? m.daily_lead_question() : m.daily_lead_testimony(),
					item.kind === 'question' ? m.daily_read_more() : m.daily_read_more_testimony()
				)
			: ''
	);
	const weekday = $derived(
		date
			? new Date(`${date}T12:00:00Z`).toLocaleDateString(getLocale(), { weekday: 'long', timeZone: 'UTC' })
			: ''
	);

	const label = $derived(
		date ? `${weekday}, ${formatDate(date, getLocale())}${offset === 0 ? ` · ${m.daily_today()}` : ''}` : ''
	);

	async function copy() {
		await navigator.clipboard.writeText(text);
		copied = true;
		setTimeout(() => (copied = false), 2000);
	}
	function move(by: number) {
		offset += by;
		copied = false;
	}
</script>

<Seo title={m.daily_title()} description={m.daily_intro()} />

<PageHead title={m.daily_title()} dek={m.daily_intro()} eyebrow={m.nav_share()} />

<div class="daily">
	<div class="daily-nav">
		<button type="button" class="pill" onclick={() => move(-1)} aria-label={m.daily_prev()}><span class="flip">←</span></button>
		<p class="daily-date" aria-live="polite">{label}</p>
		<button type="button" class="pill" onclick={() => move(1)} aria-label={m.daily_next()}><span class="flip">→</span></button>
	</div>

	{#if item}
		<pre class="card daily-post">{text}</pre>
		<div class="daily-actions">
			<button type="button" class="button" onclick={copy}>{copied ? m.daily_copied() : m.daily_copy()}</button>
			<a class="button ghost" href={whatsappUrl('', text)} target="_blank" rel="noopener">{m.daily_whatsapp()}</a>
			<a class="text-small" href={localizeHref(item.path)}>{m.daily_open_page()}</a>
		</div>
	{:else if date}
		<p class="text-muted">{m.daily_empty()}</p>
	{/if}

	<section class="mt-10 reading">
		<h2 class="font-display text-h3">{m.daily_how_title()}</h2>
		<ol class="daily-how">
			<li>{m.daily_how_1()}</li>
			<li>{m.daily_how_2()}</li>
			<li>{m.daily_how_3()}</li>
		</ol>
	</section>
</div>

<style>
	.daily {
		max-width: 40rem;
		margin-top: 1.5rem;
	}
	.daily-nav {
		display: flex;
		align-items: center;
		gap: 1rem;
	}
	.daily-date {
		flex: 1;
		text-align: center;
		font-weight: 600;
	}
	.daily-post {
		margin-top: 1rem;
		white-space: pre-wrap;
		font-family: inherit;
		line-height: 1.55;
	}
	.daily-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		align-items: center;
		margin-top: 1rem;
	}
	.daily-how {
		list-style: decimal;
		padding-inline-start: 1.25rem;
		margin-top: 0.75rem;
		display: grid;
		gap: 0.5rem;
	}
</style>
