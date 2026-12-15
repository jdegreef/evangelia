<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<svelte:head>
	<title>{m.presentations_title()} · {m.site_name()}</title>
	<meta name="description" content={m.presentations_intro()} />
</svelte:head>

<PageHead title={m.presentations_title()} dek={m.presentations_intro()} />

{#if data.presentations.length === 0}
	<p class="empty">{m.empty_list()}</p>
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
