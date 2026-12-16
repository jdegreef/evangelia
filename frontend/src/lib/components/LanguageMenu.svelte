<script lang="ts">
	/**
	 * The language button: a globe with the current language's code, opening a
	 * list of every language by its own name. One button rather than a pill
	 * for each language, so the header fits a phone however many languages the
	 * site has. `up` opens the list above the button (the footer).
	 */
	import { afterNavigate } from '$app/navigation';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref, locales } from '$lib/paraglide/runtime';
	import { LANGUAGE_NAMES } from '$lib/languages';
	import Icon from './Icon.svelte';

	let {
		path,
		up = false,
		label = false,
		id = 'language-list'
	}: { path: (locale: string) => string; up?: boolean; label?: boolean; id?: string } = $props();

	let open = $state(false);
	let wrap = $state<HTMLElement>();
	let button = $state<HTMLButtonElement>();
	afterNavigate(() => (open = false));
	const current = $derived(getLocale());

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

<div class="lang-menu" class:up bind:this={wrap}>
	<button
		bind:this={button}
		type="button"
		class="tool-btn lang-btn"
		class:labelled={label}
		aria-expanded={open}
		aria-controls={open ? id : undefined}
		aria-label={label ? undefined : `${m.nav_language()}: ${LANGUAGE_NAMES[current] ?? current}`}
		title={m.nav_language()}
		onclick={() => (open = !open)}
	>
		<Icon name="globe" size={18} />
		{#if label}<span>{LANGUAGE_NAMES[current] ?? current}</span><span class="caret" aria-hidden="true">▾</span>
		{:else}<span class="lang-code" aria-hidden="true">{current.toUpperCase()}</span>{/if}
	</button>
	{#if open}
		<div class="lang-panel" {id} role="group" aria-label={m.nav_language()}>
			<ul>
				{#each locales as locale (locale)}
					<li>
						<a
							href={localizeHref(path(locale), { locale })}
							hreflang={locale}
							lang={locale}
							data-sveltekit-reload
							aria-current={locale === current ? 'true' : undefined}
							>{LANGUAGE_NAMES[locale] ?? locale}{#if locale === current}<span class="tick" aria-hidden="true">✓</span>{/if}</a
						>
					</li>
				{/each}
			</ul>
		</div>
	{/if}
</div>

<style>
	.lang-menu {
		position: relative;
	}
	.lang-btn {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		padding: 0 10px;
	}
	.lang-code {
		font-size: 12.5px;
		letter-spacing: 0.04em;
	}
	.caret {
		font-size: 11px;
		color: var(--muted);
	}
	.lang-panel {
		position: absolute;
		top: calc(100% + 10px);
		inset-inline-end: 0;
		z-index: 60;
		width: 240px;
		padding: 6px;
		border: 1px solid var(--line);
		border-radius: 12px;
		background: var(--surface);
		box-shadow: var(--shadow-pop);
	}
	.up .lang-panel {
		top: auto;
		bottom: calc(100% + 10px);
		inset-inline-end: auto;
		inset-inline-start: 0;
	}
	ul {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		gap: 2px;
	}
	a {
		display: flex;
		align-items: center;
		justify-content: space-between;
		min-height: 44px;
		padding: 0 12px;
		border-radius: 9px;
		color: var(--text);
		font-weight: 600;
		text-decoration: none;
	}
	a:hover {
		background: var(--accent-soft);
	}
	a[aria-current] {
		color: var(--accent);
	}
	.tick {
		font-size: 14px;
	}
	@media (max-width: 560px) {
		.lang-menu:not(.up) .lang-panel {
			position: fixed;
			top: calc(var(--header-h) + 6px);
			right: 12px;
			left: 12px;
			width: auto;
		}
	}
</style>
