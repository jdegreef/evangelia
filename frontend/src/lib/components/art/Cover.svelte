<script lang="ts" module>
	// Cover art for a course or a reading plan, drawn from its slug so every
	// one is its own and stays the same: a cloth colour and a stamped pattern
	// from the family's cover set (the --cover-* tokens), the title set like
	// a book's. Decorative; the title beside it carries the meaning.
	export function coverStyle(slug: string): { tone: number; pattern: number } {
		// FNV-1a: small, stable, and well spread for short slugs.
		let h = 2166136261;
		for (const ch of slug) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0;
		return { tone: (h >>> 8) % 6, pattern: (h >>> 16) % 4 };
	}
</script>

<script lang="ts">
	let {
		slug,
		title,
		label = '',
		size = 'md',
		offset = 0
	}: { slug: string; title: string; label?: string; size?: 'sm' | 'md' | 'lg'; offset?: number } = $props();
	// offset moves a cover to the next colour and pattern, so covers side by
	// side on one shelf never look alike.
	const style = $derived.by(() => {
		const { tone, pattern } = coverStyle(slug);
		return { tone: (tone + offset) % 6, pattern: (pattern + offset) % 4 };
	});
</script>

<div class="cover cover-{size} cover-tone-{style.tone}" aria-hidden="true">
	<svg class="cover-pattern" viewBox="0 0 300 400" preserveAspectRatio="xMidYMid slice">
		<rect class="frame" x="16" y="16" width="268" height="368" rx="4" />
		{#if style.pattern === 0}
			<!-- Arches, as a church window. -->
			{#each [0, 1, 2, 3] as i (i)}
				<path d="M{90 + i * 15} 360V{290 - i * 4}a{60 - i * 15} {60 - i * 15} 0 0 1 {120 - i * 30} 0V360" />
			{/each}
		{:else if style.pattern === 1}
			<!-- Dawn rays over a horizon. -->
			{#each Array.from({ length: 11 }, (_, i) => -75 + i * 15) as a (a)}
				<path d="M150 340L150 210" transform="rotate({a} 150 340)" />
			{/each}
			<path d="M40 340h220" />
			<circle cx="150" cy="340" r="34" />
		{:else if style.pattern === 2}
			<!-- Water: still lines, as a psalm. -->
			{#each [0, 1, 2, 3, 4, 5] as i (i)}
				<path d="M40 {250 + i * 18}q27-10 55 0t55 0 55 0 55 0" />
			{/each}
		{:else}
			<!-- A lattice of small crosses. -->
			{#each [0, 1, 2, 3] as row (row)}
				{#each [0, 1, 2, 3, 4] as col (col)}
					<path d="M{70 + col * 40} {246 + row * 32}v12M{64 + col * 40} {252 + row * 32}h12" />
				{/each}
			{/each}
		{/if}
	</svg>
	<div class="cover-text">
		{#if label}<span class="cover-label">{label}</span>{/if}
		<span class="cover-title">{title}</span>
		<span class="cover-rule"></span>
	</div>
</div>
