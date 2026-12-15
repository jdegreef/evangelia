<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { CATEGORIES } from '$lib/testimonies';

	let { current = '' }: { current?: string } = $props();
	const tabs = [['', m.testimony_category_all] as const, ...CATEGORIES];
</script>

<nav class="mb-8 flex flex-wrap gap-2 border-b border-line pb-4" aria-label={m.testimonies_title()}>
	{#each tabs as [value, label] (value)}
		<a
			class="pill"
			href={localizeHref(value ? `/testimonies/category/${value}/` : '/testimonies/')}
			aria-current={current === value ? 'page' : undefined}
			>{label()}</a
		>
	{/each}
</nav>
