<script lang="ts">
	/**
	 * The live style guide: every token and shared component from app.css,
	 * drawn in the reader's current look, so a change can be checked in all
	 * six brightness modes and every palette from one page. The written rules
	 * are docs/style-guide.md.
	 */
	import { page } from '$app/state';
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Icon, { ICONS, type IconName } from '$lib/components/Icon.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import AppearanceControls from '$lib/components/AppearanceControls.svelte';
	import type { Passage } from '$lib/types';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	const GUIDE = 'https://github.com/jdegreef/evangelia/blob/main/docs/style-guide.md';
	const verse = $derived((page.data as { footerVerse?: Passage | null }).footerVerse ?? null);

	const tokens = [
		'--bg',
		'--surface',
		'--surface-2',
		'--text',
		'--muted',
		'--line',
		'--line-strong',
		'--accent',
		'--accent-soft',
		'--accent-soft-border',
		'--gold',
		'--accent-contrast'
	] as const;
	const scale = [
		['h1', 'text-h1', '1.953rem'],
		['h2', 'text-h2', '1.563rem'],
		['h3', 'text-h3', '1.25rem'],
		['body', 'text-body', '1rem'],
		['small', 'text-small', '0.875rem'],
		['eyebrow', 'text-eyebrow', '0.75rem']
	] as const;
	const icons = Object.keys(ICONS) as IconName[];
</script>

<Seo title={m.style_guide_title()} description={m.sg_intro()} noindex />
<PageHead title={m.style_guide_title()} dek={m.sg_intro()} />
<p class="sg-guide"><a href={GUIDE}>{m.sg_full_guide()} <span class="flip">→</span></a></p>

<section class="block" aria-labelledby="sg-colours">
	<div class="block-head"><h2 id="sg-colours">{m.sg_colours()}</h2></div>
	<ul class="sg-swatches">
		{#each tokens as name (name)}
			<li>
				<span class="sg-chip" style:background="var({name})" aria-hidden="true"></span>
				<code>{name}</code>
			</li>
		{/each}
	</ul>
</section>

<section class="block" aria-labelledby="sg-type">
	<div class="block-head"><h2 id="sg-type">{m.sg_type()}</h2></div>
	<div class="sg-faces">
		<div class="panel">
			<p class="panel-label">{m.sg_display()}</p>
			<p class="sg-display">{m.settings_preview_heading()}</p>
		</div>
		<div class="panel">
			<p class="panel-label">{m.sg_interface()}</p>
			<p class="sg-interface">{m.site_tagline()}</p>
		</div>
		<div class="panel">
			<p class="panel-label">{m.sg_reading()}</p>
			<p class="sg-reading">{m.home_sub()}</p>
		</div>
	</div>
	<ul class="sg-scale">
		{#each scale as [label, cls, size] (label)}
			<li>
				<code>{cls} · {size}</code>
				<span class={label.startsWith('h') ? `sg-head ${cls}` : label === 'eyebrow' ? 'eyebrow' : cls}
					>{m.site_name()}</span
				>
			</li>
		{/each}
	</ul>
</section>

<section class="block" aria-labelledby="sg-controls">
	<div class="block-head"><h2 id="sg-controls">{m.sg_controls()}</h2></div>
	<div class="sg-row">
		<a class="button" href={localizeHref('/questions/')}>{m.home_cta_questions()}</a>
		<a class="button ghost" href={localizeHref('/testimonies/')}>{m.home_cta_stories()}</a>
		<button type="button" class="pill" aria-pressed="true">{m.sg_selected()}</button>
		<button type="button" class="pill" aria-pressed="false">{m.nav_questions()}</button>
		<button type="button" class="pill" aria-pressed="false">{m.nav_testimonies()}</button>
		<span class="tool-btn" aria-hidden="true">Aa</span>
	</div>
	<div class="sg-row">
		<label class="sg-field">
			<span class="panel-label">{m.nav_search()}</span>
			<input class="field" type="search" placeholder={m.nav_search()} />
		</label>
	</div>
</section>

<section class="block" aria-labelledby="sg-cards">
	<div class="block-head"><h2 id="sg-cards">{m.sg_cards()}</h2></div>
	<ul class="tiles">
		<li>
			<a class="tile" href={localizeHref('/questions/')}>
				<span class="icon-badge"><Icon name="questions" /></span>
				<span class="tile-title">{m.nav_questions()}</span>
				<span class="tile-text">{m.home_tile_questions()}</span>
				<span class="tile-go" aria-hidden="true"><span class="flip">→</span></span>
			</a>
		</li>
		<li>
			<a class="card" href={localizeHref('/courses/')}>
				<span class="card-kind">{m.nav_courses()}</span>
				<span class="card-title">{m.courses_title()}</span>
				<span class="card-summary">{m.courses_intro()}</span>
			</a>
		</li>
		<li>
			<div class="panel">
				<p class="panel-label">{m.appearance_title()}</p>
				<p>{m.settings_intro()}</p>
			</div>
		</li>
	</ul>
</section>

{#if verse}
	<section class="block" aria-labelledby="sg-scripture">
		<div class="block-head"><h2 id="sg-scripture">{m.sg_scripture()}</h2></div>
		<VerseArt passage={verse} />
	</section>
{/if}

<section class="block" aria-labelledby="sg-icons">
	<div class="block-head"><h2 id="sg-icons">{m.sg_icons()}</h2></div>
	<ul class="sg-icons">
		{#each icons as name (name)}
			<li><span class="icon-badge"><Icon {name} /></span><code>{name}</code></li>
		{/each}
	</ul>
</section>

<section class="block sg-try" aria-labelledby="sg-try">
	<div class="block-head"><h2 id="sg-try">{m.sg_try()}</h2></div>
	<div class="card sg-try-card"><AppearanceControls idPrefix="sg" /></div>
</section>

<style>
	.sg-guide {
		margin: -12px 0 0;
		font-weight: 600;
	}
	.sg-swatches {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(170px, 1fr));
		gap: 14px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.sg-swatches li {
		display: grid;
		gap: 4px;
	}
	.sg-chip {
		display: block;
		height: 64px;
		border-radius: var(--radius-sm);
		border: 1px solid var(--line-strong);
	}
	code {
		font-size: 0.8rem;
		font-weight: 600;
	}
	.sg-faces {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
		gap: 16px;
	}
	.sg-display {
		margin: 0;
		font-family: var(--font-display);
		font-weight: 600;
		font-size: 2rem;
		line-height: 1.15;
	}
	.sg-interface {
		margin: 0;
		font-size: 1.1rem;
	}
	.sg-reading {
		margin: 0;
		font-family: var(--font-serif);
		font-size: 1.15rem;
		line-height: calc(1.6 * var(--leading));
	}
	.sg-scale {
		display: grid;
		gap: 10px;
		margin: 24px 0 0;
		padding: 0;
		list-style: none;
	}
	.sg-scale li {
		display: grid;
		grid-template-columns: 180px 1fr;
		align-items: baseline;
		gap: 16px;
		border-bottom: 1px solid var(--line);
		padding-bottom: 10px;
	}
	.sg-head {
		font-family: var(--font-display);
		font-weight: 600;
	}
	.sg-scale .eyebrow {
		margin: 0;
	}
	.sg-row {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 12px;
		margin-bottom: 16px;
	}
	.sg-field {
		display: grid;
		gap: 6px;
		width: min(420px, 100%);
	}
	.sg-icons {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
		gap: 14px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.sg-icons li {
		display: grid;
		justify-items: center;
		gap: 6px;
	}
	.sg-try-card {
		max-width: 480px;
		padding: 22px;
	}
	.sg-try-card:hover {
		transform: none;
		border-color: var(--line);
		box-shadow: var(--shadow-card);
	}
	@media (max-width: 640px) {
		.sg-scale li {
			grid-template-columns: 1fr;
			gap: 4px;
		}
	}
</style>
