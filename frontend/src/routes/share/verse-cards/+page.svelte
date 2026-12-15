<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { formatRef } from '$lib/scripture';
	import { passageText } from '$lib/share';
	import { sheets } from '$lib/verseCards';

	let { data } = $props();
	let left = $state<string[]>([]);
	let copies = $state(1);
	const id = $props.id();

	const chosen = $derived(data.passages.filter((p) => !left.includes(p.ref)));
	const printed = $derived(sheets(Array.from({ length: copies }, () => chosen).flat()));

	function toggle(ref: string) {
		left = left.includes(ref) ? left.filter((r) => r !== ref) : [...left, ref];
	}
</script>

<Seo title={m.cards_title()} description={m.cards_intro()} />

<div class="no-print">
	<PageHead title={m.cards_title()} dek={m.cards_intro()} eyebrow={m.nav_share()} />

	<fieldset class="cards-pick">
		<legend class="font-display text-h3">{m.cards_pick()}</legend>
		<ul>
			{#each data.passages as p (p.ref)}
				<li>
					<label>
						<input type="checkbox" checked={!left.includes(p.ref)} onchange={() => toggle(p.ref)} />
						{formatRef(p.ref, getLocale())}
					</label>
				</li>
			{/each}
		</ul>
	</fieldset>

	<div class="cards-actions">
		<label for={`${id}-copies`}>{m.cards_copies()}</label>
		<select id={`${id}-copies`} class="field" bind:value={copies}>
			{#each [1, 2, 3, 4] as n (n)}<option value={n}>{n}</option>{/each}
		</select>
		<button type="button" class="button" disabled={!chosen.length} onclick={() => window.print()}>
			{m.cards_print()}
		</button>
	</div>
	<p class="text-small text-muted mt-2">{m.cards_tip()}</p>
	<h2 class="font-display text-h3 mt-8">{m.cards_preview()}</h2>
</div>

{#each printed as sheet, i (i)}
	<div class="sheet">
		{#each sheet as p, j (j)}
			<div class="verse-card">
				<p class="verse-card-text">{passageText(p)}</p>
				<p class="verse-card-ref">{formatRef(p.ref, getLocale())}</p>
				<p class="verse-card-site">evangelia.life</p>
			</div>
		{/each}
	</div>
{/each}

<style>
	.cards-pick {
		margin-top: 1.5rem;
		border: 0;
		padding: 0;
	}
	.cards-pick ul {
		display: flex;
		flex-wrap: wrap;
		gap: 0.5rem 1.25rem;
		margin-top: 0.75rem;
	}
	.cards-pick label {
		display: inline-flex;
		gap: 0.4rem;
		align-items: center;
	}
	.cards-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 0.75rem;
		align-items: center;
		margin-top: 1.25rem;
	}
	.cards-actions select {
		width: auto;
	}
	.sheet {
		display: grid;
		grid-template-columns: repeat(2, 1fr);
		grid-auto-rows: 1fr;
		max-width: 44rem;
		margin-top: 1rem;
		border: 1px dashed var(--line-strong);
	}
	.verse-card {
		display: flex;
		flex-direction: column;
		justify-content: center;
		gap: 0.4rem;
		min-height: 11rem;
		padding: 1rem 1.25rem;
		border: 1px dashed var(--line-strong);
		background: var(--surface);
	}
	.verse-card-text {
		font-family: var(--font-serif);
		font-size: 0.98rem;
		line-height: 1.45;
	}
	.verse-card-ref {
		font-weight: 700;
		color: var(--accent);
	}
	.verse-card-site {
		font-size: 0.72rem;
		color: var(--muted);
	}
	@media print {
		.sheet {
			max-width: none;
			height: 100vh;
			margin: 0;
			border: 0;
		}
		.sheet + .sheet {
			break-before: page;
		}
		.verse-card {
			min-height: 0;
			background: none;
		}
	}
</style>
