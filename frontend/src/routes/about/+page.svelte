<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import { LOGIA_URL, OCHORUS_URL, OWB_SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	// What Evangelia holds to, and how it is written.
	const values: [IconName, () => string, () => string][] = [
		['courses', m.about_scripture, m.about_scripture_text],
		['testimonies', m.about_true, m.about_true_text],
		['prayer', m.about_free, m.about_free_text],
		['guides', m.about_ai, m.about_ai_text]
	];
	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<Seo title={m.about_title()} description={m.about_body()} />
<PageHead title={m.about_title()} dek={m.about_body()} />

<ul class="about-values">
	{#each values as [icon, title, text] (icon)}
		<li class="card">
			<span class="icon-badge"><Icon name={icon} size={20} /></span>
			<h2 class="card-title">{title()}</h2>
			<p class="card-summary">{text()}</p>
		</li>
	{/each}
</ul>

<div class="about-row">
	<section class="card" aria-labelledby="about-family">
		<h2 id="about-family" class="panel-label">{m.footer_family()}</h2>
		<ul class="about-family">
			<li><a href={OWB_SITE_URL}>Open Word Bible</a> <span>{m.footer_owb_line()}</span></li>
			<li><a href={LOGIA_URL}>Logia</a> <span>{m.footer_logia_line()}</span></li>
			<li><a href={ochorus}>Ochorus</a> <span>{m.footer_ochorus_line()}</span></li>
		</ul>
	</section>
	<section class="card" aria-labelledby="about-help">
		<h2 id="about-help" class="card-title">{m.about_help()}</h2>
		<p class="card-summary">{m.about_help_text()}</p>
		<div class="about-actions">
			<a class="pill" href={localizeHref('/questions/ask/')}>{m.ask_title()}</a>
			<a class="pill" href={localizeHref('/testimonies/share/')}>{m.story_cta_button()}</a>
			<a class="pill" href={localizeHref('/churches/')}>{m.churches_title()}</a>
		</div>
	</section>
</div>

<style>
	.about-values {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 16rem), 1fr));
		gap: 12px;
		margin: 0 0 16px;
		padding: 0;
		list-style: none;
	}
	.about-values .icon-badge {
		margin-bottom: 6px;
	}
	.about-values h2 {
		margin: 0;
	}
	.about-values p {
		margin: 0;
	}
	.about-row {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 22rem), 1fr));
		gap: 12px;
	}
	.about-family {
		display: grid;
		gap: 10px;
		margin: 8px 0 0;
		padding: 0;
		list-style: none;
	}
	.about-family a {
		font-weight: 600;
	}
	.about-family span {
		color: var(--muted);
		font-size: 14px;
	}
	.about-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 8px;
		margin-top: 12px;
	}
</style>
