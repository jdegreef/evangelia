<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import Prose from '$lib/components/apologetics/Prose.svelte';
	import { page } from '$app/state';
	import { SITE_URL } from '$lib/config';
	import { definedTermSetLd, plainText } from '$lib/seo';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
	// Sorted in the reader's language, so "Éxodo" sits with the E's.
	const terms = $derived([...data.terms].sort((a, b) => a.title.localeCompare(b.title, getLocale())));
</script>

<Seo
	title={m.glossary_title()}
	description={m.glossary_intro()}
	jsonLd={terms.length
		? definedTermSetLd(
				SITE_URL + page.url.pathname,
				m.glossary_title(),
				terms.map((t) => ({ term: t.title, definition: plainText(t.body), id: t.slug }))
			)
		: undefined}
/>
<PageHead eyebrow={m.questions_title()} title={m.glossary_title()} dek={m.glossary_intro()} />

{#if terms.length === 0}
	<Empty />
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
