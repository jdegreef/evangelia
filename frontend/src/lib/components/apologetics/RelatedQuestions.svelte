<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { questions }: { questions: { slug: string; title: string; summary?: string }[] } = $props();
</script>

{#if questions.length}
	<section class="panel mt-6" aria-labelledby="related">
		<h2 id="related" class="panel-label">{m.related_questions()}</h2>
		<ul class="related-list">
			{#each questions as q (q.slug)}
				<li>
					<a href={localizeHref(`/questions/${q.slug}/`)}>
						<span class="related-title">{q.title}</span>
						{#if q.summary}<span class="related-summary">{q.summary}</span>{/if}
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/if}

<style>
	.related-list {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.related-list a {
		display: grid;
		gap: 2px;
		padding: 11px 0;
		border-top: 1px solid var(--line);
		color: var(--text);
		text-decoration: none;
	}
	.related-list li:first-child a {
		border-top: 0;
		padding-top: 2px;
	}
	.related-title {
		font-family: var(--font-display);
		font-size: 17px;
		font-weight: 600;
		line-height: 1.3;
	}
	.related-list a:hover .related-title {
		color: var(--accent);
	}
	.related-summary {
		display: -webkit-box;
		-webkit-line-clamp: 1;
		line-clamp: 1;
		-webkit-box-orient: vertical;
		overflow: hidden;
		color: var(--muted);
		font-size: 14px;
		line-height: 1.5;
	}
</style>
