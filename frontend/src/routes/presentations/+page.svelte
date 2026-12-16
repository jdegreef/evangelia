<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { coverStyle } from '$lib/components/art/Cover.svelte';

	let { data } = $props();
</script>

<Seo title={m.presentations_title()} description={m.presentations_intro()} />

<PageHead title={m.presentations_title()} dek={m.presentations_intro()} />

{#if data.presentations.length === 0}
	<Empty />
{:else}
	<ul class="cards">
		{#each data.presentations as p (p.slug)}
			<li>
				<a href={localizeHref(`/presentations/${p.slug}/`)} class="card">
					<!-- A drawn title slide, 16:9, in one of the cover cloths. -->
					<span class="slide-thumb" style="background: var(--cover-{coverStyle(p.slug).tone})" aria-hidden="true">{p.title}</span>
					{#if p.audience}<span class="card-kind">{p.audience}</span>{/if}
					<span class="card-title">{p.title}</span>
					{#if p.summary}<span class="card-summary">{p.summary}</span>{/if}
					<span class="card-meta">{m.presentation_slides({ count: p.slides })}</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}

<style>
	.slide-thumb {
		display: grid;
		place-items: center;
		aspect-ratio: 16 / 9;
		margin-bottom: 8px;
		padding: 16px;
		border-radius: var(--radius-sm);
		color: var(--cover-ink);
		font-family: var(--font-display);
		font-size: 20px;
		font-weight: 600;
		line-height: 1.2;
		text-align: center;
	}
</style>
