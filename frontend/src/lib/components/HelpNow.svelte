<script lang="ts">
	/** The way to real help, on pages and searches where someone may be in danger ($lib/crisis). */
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { onclick }: { onclick?: () => void } = $props();
</script>

<aside class="help-now no-print" aria-label={m.help_title()}>
	<p>{m.help_panel()}</p>
	<a class="button" href={localizeHref('/help/')} {onclick}>{m.help_button()}</a>
</aside>

<style>
	.help-now {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 12px 20px;
		margin: 1.5rem 0;
		padding: 16px 20px;
		border: 1px solid var(--accent-soft-border);
		border-radius: var(--radius-card);
		background: var(--accent-soft);
	}
	p {
		flex: 1 1 16rem;
		margin: 0;
		font-weight: 600;
		line-height: 1.45;
	}
</style>
