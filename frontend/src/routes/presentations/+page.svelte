<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	let { data } = $props();
</script>

<svelte:head>
	<title>{m.presentations_title()} · {m.site_name()}</title>
	<meta name="description" content={m.presentations_intro()} />
</svelte:head>

<h1 class="font-serif text-4xl font-semibold">{m.presentations_title()}</h1>
<p class="mt-2 mb-8 max-w-2xl text-ink/70">{m.presentations_intro()}</p>

{#if data.presentations.length === 0}
	<p class="text-ink/70 italic">{m.empty_list()}</p>
{:else}
	<ul class="grid gap-4 sm:grid-cols-2">
		{#each data.presentations as p (p.slug)}
			<li class="rounded-lg border border-ink/10 bg-white p-5">
				<a href={localizeHref(`/presentations/${p.slug}/`)} class="block">
					<p class="text-sm text-ink/60">
						{[p.audience, m.presentation_slides({ count: p.slides })].filter(Boolean).join(' · ')}
					</p>
					<h2 class="mt-1 font-serif text-2xl font-semibold">{p.title}</h2>
					{#if p.summary}<p class="mt-2 text-ink/80">{p.summary}</p>{/if}
					<span class="mt-3 inline-block text-accent">{m.read_more()} →</span>
				</a>
			</li>
		{/each}
	</ul>
{/if}
