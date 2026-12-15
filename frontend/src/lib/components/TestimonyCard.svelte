<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { backgroundLabel, categoryLabel, whereWhen } from '$lib/testimonies';
	import type { TestimonySummary } from '$lib/types';

	let { testimony: t, large = false }: { testimony: TestimonySummary; large?: boolean } = $props();
</script>

<a href={localizeHref(`/testimonies/${t.slug}/`)} class="block h-full overflow-hidden rounded-lg border border-ink/10 bg-white">
	{#if t.image_url && !t.protect_identity}
		<img src={t.image_url} alt="" loading="lazy" class="aspect-[16/9] w-full object-cover" />
	{/if}
	<div class={large ? 'p-6' : 'p-5'}>
		<p class="flex flex-wrap gap-2 text-xs font-medium tracking-wide text-accent uppercase">
			<span>{categoryLabel(t.category)}</span>
			{#if t.background}<span class="text-ink/50">· {backgroundLabel(t.background)}</span>{/if}
			{#if t.has_video}<span class="text-ink/50">· {m.media_video()}</span>{/if}
		</p>
		<h3 class="mt-2 font-serif font-semibold {large ? 'text-3xl' : 'text-xl'}">{t.title}</h3>
		{#if whereWhen(t, getLocale())}<p class="mt-1 text-sm text-ink/60">{whereWhen(t, getLocale())}</p>{/if}
		{#if t.summary}<p class="mt-2 text-ink/80 {large ? 'text-lg' : ''}">{t.summary}</p>{/if}
		<span class="mt-3 inline-block text-accent">{m.read_more()} →</span>
	</div>
</a>
