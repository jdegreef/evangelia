<script lang="ts">
	/**
	 * The header's "Aa" button and its panel, as on Ochorus: the look of the
	 * site (brightness, colours, typeface, size, spacing, motion) without
	 * leaving the page. "Aa" rather than a gear, because it is about reading,
	 * not the account. The full page is /settings/.
	 */
	import { afterNavigate } from '$app/navigation';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { appearance } from '$lib/appearance.svelte';
	import AppearanceControls from './AppearanceControls.svelte';

	/** `up` opens the panel above the button (the menu's foot). */
	let { up = false }: { up?: boolean } = $props();
	let open = $state(false);
	let wrap = $state<HTMLElement>();
	let button = $state<HTMLButtonElement>();
	afterNavigate(() => (open = false));

	function close(focus = false) {
		open = false;
		if (focus) button?.focus();
	}
	function onWindowClick(event: MouseEvent) {
		if (open && wrap && !wrap.contains(event.target as Node)) close();
	}
	function onKeydown(event: KeyboardEvent) {
		if (open && event.key === 'Escape') close(true);
	}
</script>

<svelte:window onclick={onWindowClick} onkeydown={onKeydown} />

<div class="ap-menu" class:up bind:this={wrap}>
	<button
		bind:this={button}
		type="button"
		class="tool-btn ap-btn"
		aria-expanded={open}
		aria-controls={open ? 'appearance-panel' : undefined}
		aria-label={m.appearance_open()}
		title={m.appearance_title()}
		onclick={() => (open = !open)}
	>
		<span aria-hidden="true">Aa</span>
		{#if appearance.palette !== 'oxblood'}<span class="ap-badge" aria-hidden="true"></span>{/if}
	</button>
	{#if open}
		<div class="ap-panel" id="appearance-panel" role="group" aria-labelledby="appearance-heading">
			<div class="ap-head">
				<h2 id="appearance-heading">{m.appearance_title()}</h2>
				<a href={localizeHref('/settings/')}>{m.appearance_all()}</a>
			</div>
			<AppearanceControls idPrefix="menu" compact />
		</div>
	{/if}
</div>

<style>
	.ap-menu {
		position: relative;
	}
	.ap-btn {
		position: relative;
		font-family: var(--font-display);
		font-size: 15px;
	}
	.ap-badge {
		position: absolute;
		top: 4px;
		inset-inline-end: 4px;
		width: 7px;
		height: 7px;
		border-radius: 50%;
		background: var(--accent);
	}
	.ap-panel {
		position: absolute;
		top: calc(100% + 10px);
		inset-inline-end: 0;
		z-index: 60;
		width: min(360px, calc(100vw - 24px));
		max-height: calc(100dvh - var(--header-h) - 24px);
		overflow-y: auto;
		padding: 18px;
		border: 1px solid var(--line);
		border-radius: 12px;
		background: var(--surface);
		color: var(--text);
		box-shadow: var(--shadow-pop);
	}
	.up .ap-panel {
		top: auto;
		bottom: calc(100% + 10px);
		inset-inline-end: auto;
		inset-inline-start: 0;
	}
	.ap-head {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		margin-bottom: 14px;
	}
	.ap-head h2 {
		margin: 0;
		font-size: 1.15rem;
	}
	.ap-head a {
		font-size: 0.85rem;
		font-weight: 600;
	}
	@media (max-width: 560px) {
		.ap-panel {
			position: fixed;
			top: calc(var(--header-h) + 6px);
			right: 12px;
			left: 12px;
			width: auto;
		}
	}
</style>
