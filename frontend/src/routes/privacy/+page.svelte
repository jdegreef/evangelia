<script lang="ts">
	/**
	 * What the site keeps and why, in plain words ($lib/privacy/<language>.md).
	 * A language without its own text yet reads the English, marked as English:
	 * better than no notice. Change the text whenever what the site keeps changes.
	 */
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { renderMarkdown } from '$lib/markdown';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import en from '$lib/privacy/en.md?raw';
	import es from '$lib/privacy/es.md?raw';
	import pt from '$lib/privacy/pt.md?raw';

	const texts: Record<string, string> = { en, es, pt };
	const locale = getLocale();
	const own = locale in texts;
	const text = (texts[locale] ?? en).replace('{feedback}', m.feedback_link());
	const html = renderMarkdown(text, locale, (href) => localizeHref(href));
</script>

<Seo title={m.privacy_title()} description={m.privacy_title()} noindex={!own} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.privacy_title()} />
	<div class="reading" lang={own ? undefined : 'en'} dir={own ? undefined : 'ltr'}>{@html html}</div>
</div>
