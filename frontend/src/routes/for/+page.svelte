<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { HUBS } from '$lib/hubs';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { hubText } from './hubText';
</script>

<Seo title={m.hubs_title()} description={m.hubs_intro()} />
<PageHead title={m.hubs_title()} dek={m.hubs_intro()} />

<ul class="cards">
	{#each HUBS as hub (hub.key)}
		<li>
			<a class="card" href={localizeHref(`/for/${hub.key}/`)}>
				<span class="card-title">{hubText[hub.key].title()}</span>
				<span class="card-summary">{hubText[hub.key].card()}</span>
			</a>
		</li>
	{/each}
</ul>
