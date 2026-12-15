<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Prose from '$lib/components/apologetics/Prose.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	// Sorted in the reader's language, so "Éxodo" sits with the E's.
	const terms = $derived([...data.terms].sort((a, b) => a.title.localeCompare(b.title, getLocale())));
</script>

<svelte:head>
	<title>{m.glossary_title()} · {m.site_name()}</title>
	<meta name="description" content={m.glossary_intro()} />
</svelte:head>
<PageHead eyebrow={m.questions_title()} title={m.glossary_title()} dek={m.glossary_intro()} />

{#if terms.length === 0}
	<p class="empty">{m.empty_list()}</p>
{:else}
	<dl class="mx-auto max-w-2xl">
		{#each terms as term (term.slug)}
			<div id={term.slug} class="border-t border-line py-6">
				<dt class="font-serif text-2xl font-semibold"><a href="#{term.slug}">{term.title}</a></dt>
				<dd>
					<Prose source={term.body} />
					{#if term.related.length}
						<ul class="mt-3 flex flex-wrap gap-2">
							{#each term.related as q (q.slug)}
								<li><a class="pill" href={localizeHref(`/questions/${q.slug}/`)}>{q.title}</a></li>
							{/each}
						</ul>
					{/if}
				</dd>
			</div>
		{/each}
	</dl>
{/if}
