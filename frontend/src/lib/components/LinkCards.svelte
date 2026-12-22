<script lang="ts" module>
	/** A card linking to any page: what kind it is, its title and summary. */
	export interface LinkCard {
		href: string;
		kind: string;
		title: string;
		summary?: string;
	}
</script>

<script lang="ts">
	// Cards for a mixed list (a question's further reading, a topic's pieces),
	// each already a de-localized path; the reader's language is added here.
	import { localizeHref } from '$lib/paraglide/runtime';

	let { cards }: { cards: LinkCard[] } = $props();
</script>

<ul class="cards">
	{#each cards as card (card.href)}
		<li>
			<a href={localizeHref(card.href)} class="card">
				<span class="card-kind">{card.kind}</span>
				<span class="card-title">{card.title}</span>
				{#if card.summary}<span class="card-summary">{card.summary}</span>{/if}
			</a>
		</li>
	{/each}
</ul>
