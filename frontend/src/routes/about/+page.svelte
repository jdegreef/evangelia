<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import { LOGIA_URL, OCHORUS_URL, OWB_SITE_URL } from '$lib/config';
	import { PUBLISHER } from '$lib/publisher';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	// What Evangelia holds to, and how it is written.
	const values: [IconName, () => string, () => string][] = [
		['courses', m.about_scripture, m.about_scripture_text],
		['testimonies', m.about_true, m.about_true_text],
		['prayer', m.about_free, m.about_free_text],
		['guides', m.about_ai, m.about_ai_text]
	];
	// The languages whose Questions hub has the page on the creed.
	const creedExplained = ['en', 'es', 'pt', 'hi', 'zh'].includes(getLocale());
	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<Seo title={m.about_title()} description={m.about_body()} />
<PageHead title={m.about_title()} dek={m.about_body()} />

{#if PUBLISHER}
	<section class="card about-publisher" aria-labelledby="about-publisher">
		<h2 id="about-publisher" class="card-title">{m.about_publisher()}</h2>
		<p class="card-summary">{m.about_publisher_text({ name: PUBLISHER })}</p>
	</section>
{/if}

<!-- The statement of faith. The creed and the paragraph on Scripture are Open
     Word Bible's own (its i18n "beliefs"): change them there first. -->
<section class="reading about-beliefs" id="beliefs" aria-labelledby="beliefs-title">
	<h2 id="beliefs-title">{m.beliefs_title()}</h2>
	<div class="creed">
		<p>{m.beliefs_creed_1()}</p>
		<p>{m.beliefs_creed_2()}</p>
		<p>{m.beliefs_creed_3()} {m.beliefs_amen()}</p>
	</div>
	{#if m.beliefs_creed_note()}<p class="creed-note">{m.beliefs_creed_note()}</p>{/if}
	<p>{m.beliefs_scripture()}</p>
	<p>{m.beliefs_gospel()}</p>
	<p>{m.beliefs_differ()}</p>
	<div class="about-actions">
		{#if creedExplained}
			<a class="pill" href={localizeHref('/questions/what-do-christians-believe/')}>{m.beliefs_creed_link()}</a>
		{/if}
		<a class="pill" href={localizeHref('/questions/denominations/')}>{m.beliefs_differ_link()}</a>
	</div>
</section>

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
	.about-publisher {
		margin-bottom: 28px;
	}
	.about-publisher p {
		margin: 0;
	}
	.about-beliefs {
		margin: 0 0 32px;
	}
	.about-beliefs h2 {
		margin-top: 0;
	}
	.creed {
		margin-bottom: 1.1rem;
		border-inline-start: 3px solid var(--gold);
		padding-inline-start: 1rem;
	}
	.creed p:last-child {
		margin-bottom: 0;
	}
	.about-beliefs .creed-note {
		font-size: 0.85em;
		color: var(--muted);
	}
	.about-beliefs .pill {
		font-family: var(--font-sans);
		text-decoration: none;
	}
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
