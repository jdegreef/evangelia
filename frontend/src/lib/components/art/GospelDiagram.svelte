<!-- The drawing for each step of The Bridge and of The gospel for a child,
     built up step by step as you would sketch it on a napkin. Drawn in the
     theme's --art-* tokens, so it turns to lamplight with the page. -->
<script lang="ts" module>
	export const DIAGRAMS = ['the-bridge', 'the-gospel-for-a-child'] as const;
	export type Diagram = (typeof DIAGRAMS)[number];
	export const hasDiagram = (slug: string): slug is Diagram => (DIAGRAMS as readonly string[]).includes(slug);
</script>

<script lang="ts">
	import { m } from '$lib/paraglide/messages';

	let { slug, step, label }: { slug: Diagram; step: number; label: string } = $props();
</script>

<figure class="gospel-diagram">
	<svg viewBox="0 0 320 150" role="img" aria-label={label}>
		{#if slug === 'the-bridge'}
			{#if step === 0}
				<path class="ground" d="M0 150V62H320V150Z" />
				<path class="heart" d="M160 40c-6-9-20-6-20 4 0 8 10 13 20 21 10-8 20-13 20-21 0-10-14-13-20-4z" />
			{:else}
				<path class="ground" d="M0 150V62H96L112 150Z" />
				<path class="ground" d="M320 150V62H224L208 150Z" />
				<text class="gap-label" x="160" y="144">{m.diagram_sin()}</text>
			{/if}
			<text class="label" x="44" y="54">{m.diagram_us()}</text>
			<text class="label" x="276" y="54">{m.diagram_god()}</text>
			{#if step === 2}
				<g class="tries">
					<path d="M84 58Q112 26 128 96" />
					<path d="M80 58Q118 10 146 104" />
					<path d="M76 58Q126 0 166 112" />
				</g>
				<text class="small" x="160" y="18">{m.diagram_efforts()}</text>
			{/if}
			{#if step >= 3}
				<path class="cross" d="M92 60H228M160 60V30M160 60V110" />
				<text class="label" x="160" y="22">{m.diagram_jesus()}</text>
			{/if}
			{#if step >= 4}
				<g class="walker" transform="translate(196 34)">
					<circle cx="0" cy="0" r="5" />
					<path d="M0 5V16M0 16L-5 25M0 16L5 25M-6 10H6" />
				</g>
			{/if}
		{:else if step === 0}
			<circle class="sun" cx="232" cy="46" r="22" />
			<path class="far" d="M0 150V104C60 84 120 92 170 100S270 86 320 96V150Z" />
			<path class="ground" d="M0 150V122C90 108 210 116 320 112V150Z" />
			<g class="walker" transform="translate(110 84)">
				<circle cx="0" cy="0" r="7" />
				<path d="M0 7V24M0 24L-7 36M0 24L7 36M-9 14H9" />
			</g>
			<g class="stars"><path d="M60 30l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" /><path d="M150 18l1.5 4 4 1.5-4 1.5-1.5 4-1.5-4-4-1.5 4-1.5z" /></g>
		{:else if step === 1}
			<path class="heart" d="M160 46c-12-18-44-12-44 10 0 20 24 34 44 54 20-20 44-34 44-54 0-22-32-28-44-10z" />
			<path class="crack" d="M160 46l-8 18 12 12-10 14 6 20" />
		{:else if step === 2}
			<path class="far" d="M0 150V120C90 108 210 116 320 112V150Z" />
			<path class="beam" d="M160 0L120 120H200Z" />
			<path class="star" d="M160 20l5 13 13 5-13 5-5 13-5-13-13-5 13-5z" />
		{:else if step === 3}
			<circle class="sun" cx="160" cy="116" r="32" />
			<path class="ground" d="M0 150V116H320V150Z" />
			<path class="cross" d="M110 116V50M94 70H126" />
			<path class="tomb" d="M196 116V96a26 26 0 0 1 52 0v20" />
			<circle class="stone" cx="268" cy="104" r="12" />
		{:else}
			<path class="heart" d="M160 34c-10-15-36-10-36 8 0 16 20 28 36 44 16-16 36-28 36-44 0-18-26-23-36-8z" />
			<g class="walker" transform="translate(118 96)">
				<circle cx="0" cy="0" r="7" />
				<path d="M0 7V24M0 24L-7 36M0 24L7 36M-9 14H22" />
			</g>
			<g class="walker" transform="translate(202 96)">
				<circle cx="0" cy="0" r="7" />
				<path d="M0 7V24M0 24L-7 36M0 24L7 36M-22 14H9" />
			</g>
		{/if}
	</svg>
</figure>

<style>
	.gospel-diagram {
		margin: 0.75rem 0 1rem;
		padding: 0.75rem;
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
	}
	svg {
		display: block;
		width: 100%;
		max-width: 26rem;
		margin: 0 auto;
		overflow: hidden;
	}
	.ground {
		fill: color-mix(in srgb, var(--accent) 30%, var(--surface));
	}
	.far {
		fill: color-mix(in srgb, var(--accent) 16%, var(--surface));
	}
	.sun,
	.beam {
		fill: var(--art-sun);
	}
	.beam {
		opacity: 0.6;
	}
	.heart,
	.star {
		fill: var(--accent);
	}
	.crack {
		fill: none;
		stroke: var(--surface);
		stroke-width: 4;
		stroke-linejoin: round;
	}
	.stars path {
		fill: var(--gold);
	}
	.tries path {
		fill: none;
		stroke: var(--muted);
		stroke-width: 2;
		stroke-dasharray: 4 4;
	}
	.cross {
		fill: none;
		stroke: var(--accent);
		stroke-width: 7;
		stroke-linecap: round;
	}
	.tomb {
		fill: var(--art-far);
		stroke: var(--art-line);
		stroke-width: 2;
	}
	.stone {
		fill: var(--art-far);
		stroke: var(--art-line);
		stroke-width: 2;
	}
	.walker {
		fill: none;
		stroke: var(--text);
		stroke-width: 2.5;
		stroke-linecap: round;
	}
	.walker circle {
		fill: var(--text);
	}
	text {
		fill: var(--text);
		font-family: var(--font-sans);
		text-anchor: middle;
	}
	.label {
		font-size: 15px;
		font-weight: 600;
	}
	.gap-label {
		fill: var(--accent);
		font-size: 14px;
		font-weight: 600;
	}
	.small {
		fill: var(--muted);
		font-size: 10px;
	}
</style>
