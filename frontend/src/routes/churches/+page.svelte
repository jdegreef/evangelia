<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { SITE_URL } from '$lib/config';
	import { snippet, WIDGETS, type Widget } from '$lib/embed';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';

	const names: Record<Widget, () => string> = {
		question: m.embed_question_label,
		testimony: m.embed_testimony_label
	};
	let copied = $state<Widget | null>(null);
	async function copy(w: Widget) {
		await navigator.clipboard.writeText(snippet(SITE_URL, w, getLocale()));
		copied = w;
		setTimeout(() => (copied = null), 2000);
	}
</script>

<Seo title={m.churches_title()} description={m.churches_intro()} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.churches_title()} dek={m.churches_intro()} />

	{#each WIDGETS as w (w)}
		<section class="mt-10" aria-labelledby={`w-${w}`}>
			<h2 id={`w-${w}`} class="font-display text-h2">{names[w]()}</h2>
			<p class="mt-2">{w === 'question' ? m.churches_question_text() : m.churches_testimony_text()}</p>
			<pre class="snippet"><code>{snippet(SITE_URL, w, getLocale())}</code></pre>
			<button type="button" class="pill" onclick={() => copy(w)}>{copied === w ? m.share_copied() : m.churches_copy()}</button>
			<p class="text-small text-muted mt-4">{m.churches_preview()}</p>
			<iframe
				class="preview"
				src={localizeHref(`/embed/${w}/`)}
				title={names[w]()}
				loading="lazy"
				onload={(e) => {
					const f = e.currentTarget as HTMLIFrameElement;
					const card = f.contentDocument?.querySelector('.embed-card') as HTMLElement | null;
					if (card) f.style.height = card.offsetHeight + 8 + 'px';
				}}
			></iframe>
		</section>
	{/each}

	<section class="panel mt-10">
		<h2 class="panel-label">{m.churches_more()}</h2>
		<p>{m.churches_more_text()}</p>
		<ul class="mt-3 flex flex-wrap gap-2">
			<li><a class="pill" href={localizeHref('/courses/')}>{m.nav_courses()}</a></li>
			<li><a class="pill" href={localizeHref('/plans/')}>{m.nav_plans()}</a></li>
			<li><a class="pill" href={localizeHref('/presentations/')}>{m.nav_presentations()}</a></li>
			<li><a class="pill" href={localizeHref('/new/')}>{m.new_title()}</a></li>
			<li><a class="pill" href={localizeHref('/testimonies/share/church/')}>{m.kit_cta_button()}</a></li>
		</ul>
	</section>
</div>

<style>
	.snippet {
		margin: 1rem 0 0.75rem;
		padding: 0.75rem 1rem;
		overflow-x: auto;
		font-size: 0.8rem;
		background: var(--surface-2);
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
		white-space: pre-wrap;
		word-break: break-all;
	}
	.preview {
		display: block;
		width: 100%;
		height: 320px;
		margin-top: 0.5rem;
		border: 0;
		color-scheme: light dark;
	}
</style>
