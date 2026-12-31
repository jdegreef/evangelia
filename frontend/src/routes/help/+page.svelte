<script lang="ts">
	/**
	 * Help for someone in danger: who to call, first, before anything to read.
	 * Kept short and plain on purpose; it is not a place for an article.
	 */
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import VerseArt from '$lib/components/VerseArt.svelte';
	import { directoryUrl, LINES_CHECKED, linesFor, telHref } from '$lib/crisis';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { data } = $props();
	const lines = linesFor(getLocale());
	const countries = new Intl.DisplayNames([getLocale(), 'en'], { type: 'region' });
	const checked = new Intl.DateTimeFormat(getLocale(), { dateStyle: 'long', timeZone: 'UTC', calendar: 'gregory' }).format(
		new Date(LINES_CHECKED)
	);
</script>

<Seo title={m.help_title()} description={m.help_dek()} />

<div class="mx-auto max-w-2xl" data-no-reveal>
	<PageHead title={m.help_title()} dek={m.help_dek()} />
	<p class="danger">{m.help_danger()}</p>

	<section aria-labelledby="help-lines">
		<h2 id="help-lines" class="list-group">{m.help_lines()}</h2>
		<ul class="lines">
			{#each lines as line (line.country)}
				<li>
					<a class="card line" href={telHref(line)}>
						<span class="line-who">
							<span class="line-country">{countries.of(line.country)}</span>
							<span class="line-name"><bdi>{line.name}</bdi>{#if line.allDay}&ensp;·&ensp;{m.help_all_day()}{/if}</span>
							{#if line.otherwise}<span class="line-name">{m.help_not_all_day({ number: line.otherwise })}</span>{/if}
						</span>
						<span class="line-number"
							><bdi dir="ltr">{line.number}</bdi>{#if line.extension}<small>{m.help_extension({ number: line.extension })}</small>{/if}</span
						>
					</a>
				</li>
			{/each}
		</ul>
		<p class="note">{m.help_checked({ date: checked })}</p>
	</section>

	<section class="panel mt-8" aria-labelledby="help-country">
		<h2 id="help-country" class="font-serif text-2xl font-semibold">{m.help_country()}</h2>
		<p class="mt-3">{m.help_country_text()}</p>
		<p class="mt-4"><a class="button" href={directoryUrl(getLocale())} rel="noopener">{m.help_country_button()}</a></p>
	</section>

	<section aria-labelledby="help-while">
		<h2 id="help-while" class="list-group">{m.help_while()}</h2>
		<ul class="while">
			<li>{m.help_while_1()}</li>
			<li>{m.help_while_2()}</li>
			<li>{m.help_while_3()}</li>
		</ul>
	</section>

	{#if data.verse}
		<section aria-label={m.help_god()}><VerseArt passage={data.verse} label={m.help_god()} /></section>
	{/if}
	<p class="note">{m.help_not_service()}</p>
</div>

<style>
	.danger {
		margin: 0;
		padding: 16px 20px;
		border-radius: var(--radius-card);
		border: 1px solid var(--accent-soft-border);
		background: var(--accent-soft);
		font-size: 18px;
		font-weight: 600;
	}
	.lines {
		display: grid;
		gap: 10px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.line {
		display: flex !important;
		flex-direction: row !important;
		align-items: center;
		justify-content: space-between;
		gap: 16px;
	}
	.line-who {
		display: grid;
		gap: 2px;
		min-width: 0;
	}
	.line-country {
		font-weight: 600;
	}
	.line-name {
		font-size: 14px;
		color: var(--muted);
	}
	.line-number {
		display: grid;
		flex: none;
		justify-items: end;
		font-size: 20px;
		font-weight: 700;
		color: var(--accent);
	}
	.line-number small {
		font-size: 13px;
		font-weight: 600;
	}
	.while {
		display: grid;
		gap: 8px;
		margin: 0;
		padding-inline-start: 1.25rem;
		list-style: disc;
		font-size: 18px;
	}
	.note {
		margin: 16px 0 0;
		font-size: 14px;
		color: var(--muted);
	}
</style>
