<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<svelte:head><title>{m.questions_title()} · {m.site_name()}</title></svelte:head>
<PageHead title={m.questions_title()} dek={m.questions_intro()} />
{#if data.topics.length === 0}
	<p class="empty">{m.empty_list()}</p>
{:else}
	<ul class="cards">
		{#each data.topics as topic (topic.slug)}
			<li>
				<a class="card" href={localizeHref(`/questions/${topic.slug}/`)}>
					<span class="card-title">{topic.question || topic.name}</span>
					{#if topic.summary}<span class="card-summary">{topic.summary}</span>{/if}
				</a>
			</li>
		{/each}
	</ul>
{/if}
