<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { questions }: { questions: { slug: string; title: string }[] } = $props();
</script>

{#if questions.length}
	<section class="panel mt-6" aria-labelledby="related">
		<h2 id="related" class="panel-label">{m.related_questions()}</h2>
		<ul class="flex flex-wrap gap-2">
			{#each questions as q (q.slug)}
				<li><a class="pill" href={localizeHref(`/questions/${q.slug}/`)}>{q.title}</a></li>
			{/each}
		</ul>
	</section>
{/if}
