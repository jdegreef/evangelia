<script lang="ts">
	/**
	 * One of the wide header's doors that opens a panel: the sections of a
	 * group, each with an icon and a line on what it holds. Opens on click
	 * (not hover), closes on Escape, a click outside or a navigation.
	 */
	import { afterNavigate } from '$app/navigation';
	import { localizeHref } from '$lib/paraglide/runtime';
	import Icon, { type IconName } from './Icon.svelte';

	interface Item {
		href: string;
		icon: IconName;
		title: string;
		line: string;
	}
	let { label, items, id, current }: { label: string; items: Item[]; id: string; current: (href: string) => 'page' | undefined } =
		$props();

	let open = $state(false);
	let wrap = $state<HTMLElement>();
	let button = $state<HTMLButtonElement>();
	afterNavigate(() => (open = false));
	const active = $derived(items.some((item) => current(item.href)));

	function onWindowClick(event: MouseEvent) {
		if (open && wrap && !wrap.contains(event.target as Node)) open = false;
	}
	function onKeydown(event: KeyboardEvent) {
		if (open && event.key === 'Escape') {
			open = false;
			button?.focus();
		}
	}
</script>

<svelte:window onclick={onWindowClick} onkeydown={onKeydown} />

<div class="nav-menu" bind:this={wrap}>
	<button
		bind:this={button}
		type="button"
		class="nav-link"
		class:active
		aria-expanded={open}
		aria-controls={open ? id : undefined}
		onclick={() => (open = !open)}
		>{label}<svg class="caret" width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"
			><path d="M2 3.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" /></svg
		></button
	>
	{#if open}
		<div class="nav-panel" {id}>
			<ul>
				{#each items as item (item.href)}
					<li>
						<a href={localizeHref(item.href)} aria-current={current(item.href)}>
							<span class="nav-icon"><Icon name={item.icon} size={18} /></span>
							<span class="nav-text"><span class="nav-title">{item.title}</span><span class="nav-line">{item.line}</span></span>
						</a>
					</li>
				{/each}
			</ul>
		</div>
	{/if}
</div>

<style>
	.nav-menu {
		position: relative;
	}
	button.nav-link {
		gap: 6px;
		border: 0;
		background: none;
		font-family: inherit;
		cursor: pointer;
	}
	button.nav-link.active {
		color: var(--accent);
		font-weight: 600;
		background: var(--accent-soft);
	}
	button.nav-link[aria-expanded='true'] {
		color: var(--text);
		background: var(--accent-soft);
	}
	.caret {
		transition: transform var(--fast) ease;
	}
	[aria-expanded='true'] .caret {
		transform: rotate(180deg);
	}
	.nav-panel {
		position: absolute;
		top: calc(100% + 12px);
		left: 50%;
		z-index: 60;
		width: 520px;
		transform: translateX(-50%);
		padding: 10px;
		border: 1px solid var(--line);
		border-radius: 12px;
		background: var(--surface);
		box-shadow: var(--shadow-pop);
	}
	ul {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 4px;
		list-style: none;
		margin: 0;
		padding: 0;
	}
	a {
		display: flex;
		align-items: flex-start;
		gap: 10px;
		padding: 10px;
		border-radius: 9px;
		color: var(--text);
		text-decoration: none;
	}
	a:hover,
	a[aria-current] {
		background: var(--accent-soft);
	}
	.nav-icon {
		display: grid;
		place-items: center;
		flex: none;
		width: 32px;
		height: 32px;
		border-radius: 50%;
		background: var(--accent-soft);
		color: var(--accent);
	}
	.nav-text {
		display: grid;
		gap: 1px;
	}
	.nav-title {
		font-size: 15px;
		font-weight: 600;
		line-height: 1.3;
	}
	.nav-line {
		color: var(--muted);
		font-size: 13px;
		line-height: 1.35;
	}
</style>
