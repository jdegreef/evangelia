<script lang="ts">
	/**
	 * "I want to follow Jesus": the good news, how to answer it, a prayer, and
	 * then a person and a church, for the home page's door of that name. The
	 * long answer is the question /questions/become-a-christian/; what comes
	 * after a yes is /new/.
	 */
	import { page } from '$app/state';
	import ConnectForm from '$lib/components/ConnectForm.svelte';
	import Icon, { type IconName } from '$lib/components/Icon.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import ShareBar from '$lib/components/ShareBar.svelte';
	import { SITE_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { formatRef, owbUrl } from '$lib/scripture';

	let { data } = $props();

	const news = [
		[m.follow_news_1, 'JHN.3.16'],
		[m.follow_news_2, 'ROM.3.23'],
		[m.follow_news_3, '1CO.15.3-4'],
		[m.follow_news_4, 'EPH.2.8-9']
	] as const;
	const next: [IconName, string, () => string, () => string][] = [
		['about', '/new/', m.follow_next_yes, m.follow_next_yes_text],
		['plans', '/plans/meet-jesus/', m.follow_next_unsure, m.follow_next_unsure_text],
		['questions', '/questions/', m.follow_next_question, m.follow_next_question_text]
	];
</script>

{#snippet verse(ref: string)}
	{@const passage = data.passages[ref]}
	{#if passage}
		<blockquote class="passage">
			{#each passage.verses as v (v.verse)}<sup>{v.verse}</sup>{v.text}{' '}{/each}
			<cite><a href={owbUrl(passage.ref, getLocale())}>{formatRef(passage.ref, getLocale())}</a></cite>
		</blockquote>
	{/if}
{/snippet}

<Seo title={m.home_path_follow()} description={m.follow_intro()} />

<div class="mx-auto max-w-2xl">
	<header class="page-head">
		<h1>{m.home_path_follow()}</h1>
		<p class="dek">{m.follow_intro()}</p>
	</header>

	<section aria-labelledby="news">
		<h2 id="news" class="font-display text-h2">{m.follow_news_title()}</h2>
		<ol class="news">
			{#each news as [line, ref] (ref)}
				<li>
					<p class="news-line">{line()}</p>
					{@render verse(ref)}
				</li>
			{/each}
		</ol>
	</section>

	<section class="mt-10" aria-labelledby="answer">
		<h2 id="answer" class="font-display text-h2">{m.follow_answer_title()}</h2>
		<ul class="points">
			<li>{m.follow_answer_1()}</li>
			<li>{m.follow_answer_2()}</li>
			<li>{m.follow_answer_3()}</li>
		</ul>
		{@render verse('ROM.10.9')}
	</section>

	<section class="panel mt-10" aria-labelledby="pray">
		<h2 id="pray" class="font-display text-h2">{m.follow_pray_title()}</h2>
		<p class="mt-2">{m.follow_pray_intro()}</p>
		<p class="prayer">{m.follow_prayer()}</p>
		<p>{m.follow_pray_after()}</p>
	</section>

	<section class="mt-10" aria-labelledby="next">
		<h2 id="next" class="font-display text-h2 mb-4">{m.follow_next_title()}</h2>
		<ul class="paths no-print">
			{#each next as [icon, href, title, text] (href)}
				<li>
					<a class="path" href={localizeHref(href)}>
						<span class="icon-badge"><Icon name={icon} size={20} /></span>
						<span class="path-text">
							<span class="path-title">{title()}</span>
							<span class="path-line">{text()}</span>
						</span>
						<span class="path-go" aria-hidden="true"><span class="flip">→</span></span>
					</a>
				</li>
			{/each}
		</ul>
	</section>

	<section id="talk" class="mt-10" aria-labelledby="talk-title">
		<h2 id="talk-title" class="font-display text-h2">{m.follow_talk_title()}</h2>
		<p class="mt-2">{m.follow_talk_text()}</p>
		<ConnectForm />
	</section>

	<section id="church" class="mt-10" aria-labelledby="church-title">
		<h2 id="church-title" class="font-display text-h2">{m.follow_church_title()}</h2>
		<p class="mt-2">{m.follow_church_text()}</p>
		<ul class="points">
			<li>{m.follow_church_1()}</li>
			<li>{m.follow_church_2()}</li>
			<li>{m.follow_church_3()}</li>
			<li>{m.follow_church_4()}</li>
		</ul>
		<p>{m.follow_church_warn()}</p>
		<p class="mt-3">{m.follow_church_tell()}</p>
	</section>

	<p class="text-small text-muted mt-8">{m.scripture_credit()}</p>
	<ShareBar url={SITE_URL + page.url.pathname} title={m.home_path_follow()} heading={m.share_page_heading()} message={m.share_page_message()} />
</div>

<style>
	.news {
		list-style: decimal;
		padding-inline-start: 1.5rem;
		margin: 1rem 0 0;
	}
	.news > li::marker {
		color: var(--gold);
		font-family: var(--font-display);
		font-weight: 600;
	}
	.news-line {
		font-weight: 600;
		margin-bottom: 0.25rem;
	}
	.points {
		list-style: disc;
		padding-inline-start: 1.5rem;
		margin: 0.75rem 0 1rem;
		display: grid;
		gap: 0.5rem;
	}
	.prayer {
		margin: 1rem 0;
		font-family: var(--font-serif);
		font-size: 1.18rem;
		line-height: calc(1.7 * var(--leading));
	}
</style>
