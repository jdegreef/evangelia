<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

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
					{#if p.audience}<span class="card-kind">{p.audience}</span>{/if}
					<span class="card-title">{p.title}</span>
					{#if p.summary}<span class="card-summary">{p.summary}</span>{/if}
					<span class="card-meta">{m.presentation_slides({ count: p.slides })}</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
