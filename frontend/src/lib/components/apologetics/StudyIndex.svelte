<script lang="ts">
	import Empty from '$lib/components/Empty.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import type { StudySection, StudySummary } from '$lib/types';
	import { SECTIONS } from './sections';

	let { section, studies }: { section: StudySection; studies: StudySummary[] } = $props();
	const info = $derived(SECTIONS[section]);
</script>

<Seo title={info.title()} description={info.intro()} />
<PageHead eyebrow={m.questions_title()} title={info.title()} dek={info.intro()} />
{#if studies.length === 0}
	<Empty />
{:else}
	<ol class="cards">
		{#each studies as study, i (study.slug)}
			<li>
				<a class="card" href={localizeHref(`${info.path}${study.slug}/`)}>
					{#if section === 'path'}<span class="card-kind">{m.step_n({ n: String(i + 1) })}</span>{/if}
					<span class="card-title">{study.title}</span>
					{#if study.summary}<span class="card-summary">{study.summary}</span>{/if}
				</a>
			</li>
		{/each}
	</ol>
{/if}
