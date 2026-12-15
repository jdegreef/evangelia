<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<Seo title={m.questions_title()} description={m.questions_intro()} />
<h1 class="font-serif text-4xl font-semibold">{m.questions_title()}</h1>
<p class="mt-2 mb-8 text-ink/70">{m.questions_intro()}</p>
{#if data.topics.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2">
		{#each data.topics as topic (topic.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-5">
				<a href={localizeHref(`/questions/${topic.slug}/`)}>
					<h2 class="font-serif text-xl font-semibold">{topic.question || topic.name}</h2>
					{#if topic.summary}<p class="mt-2 text-ink/80">{topic.summary}</p>{/if}
				</a>
			</li>
		{/each}
	</ul>
{/if}
