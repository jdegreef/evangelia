<script lang="ts">
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
	import { CATEGORIES } from '$lib/testimonies';

	let { current = '' }: { current?: string } = $props();
	const tabs = [['', m.testimony_category_all] as const, ...CATEGORIES];
</script>

<nav class="mb-8 flex flex-wrap gap-2 border-b border-ink/10 pb-3">
	{#each tabs as [value, label] (value)}
		<a
			href={localizeHref(value ? `/testimonies/category/${value}/` : '/testimonies/')}
			aria-current={current === value ? 'page' : undefined}
			class="rounded-full border border-ink/20 px-3 py-1 text-sm"
			class:bg-ink={current === value}
			class:text-white={current === value}>{label()}</a
		>
	{/each}
</nav>
