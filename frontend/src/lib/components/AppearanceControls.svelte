<script lang="ts">
	/**
	 * The appearance choices ($lib/appearance) as radio groups: brightness,
	 * colours, typeface, text size, line spacing and motion. Used by the
	 * header's Aa panel and by /settings/. Each choice is shown by looking at
	 * it, as on Ochorus: a little page in its own brightness, a swatch in its
	 * own colours, "Aa" in its own face.
	 *
	 * The previews are drawn in each look's literal colours (from app.css),
	 * not the tokens: the tokens hold the APPLIED look, and a preview that read
	 * them would show the current choice six times. This is the one component
	 * allowed literal colours.
	 */
	import { m } from '$lib/paraglide/messages';
	import {
		FONTS,
		LEADINGS,
		PALETTES,
		SIZE_PERCENT,
		SIZES,
		stepSize,
		THEMES,
		type Font,
		type Leading,
		type Palette,
		type Theme
	} from '$lib/appearance';
	import { appearance, resetAppearance, setAppearance } from '$lib/appearance.svelte';

	let { idPrefix = 'ap', compact = false }: { idPrefix?: string; compact?: boolean } = $props();

	const themeLabel: Record<Theme, () => string> = {
		auto: m.theme_auto,
		light: m.theme_light,
		sepia: m.theme_sepia,
		dark: m.theme_dark,
		night: m.theme_night,
		contrast: m.theme_contrast
	};
	// Ground, ink and rule of each brightness, under the house palette.
	const LOOK: Record<Exclude<Theme, 'auto'>, [string, string, string]> = {
		light: ['#faf6ef', '#221c15', '#8a2f2a'],
		sepia: ['#f4ecd8', '#40331f', '#8a2f2a'],
		dark: ['#16130f', '#ece3d4', '#ec958a'],
		night: ['#000000', '#d4cec4', '#e0b45c'],
		contrast: ['#ffffff', '#000000', '#6b1d18']
	};
	const paletteLabel: Record<Palette, () => string> = {
		oxblood: m.palette_oxblood,
		cathedral: m.palette_cathedral,
		olive: m.palette_olive,
		hearth: m.palette_hearth,
		dawn: m.palette_dawn,
		monastery: m.palette_monastery
	};
	// Each palette's accent in light and in dark, as app.css sets them.
	const SWATCH: Record<Palette, [string, string]> = {
		oxblood: ['#8a2f2a', '#ec958a'],
		cathedral: ['#1f3a6e', '#93b4ee'],
		olive: ['#2f5a3a', '#9fd0a8'],
		hearth: ['#8c3b1e', '#eba98a'],
		dawn: ['#6b3a7a', '#d3a8e6'],
		monastery: ['#3b4a5c', '#a9bdd4']
	};
	const fontLabel: Record<Font, () => string> = { book: m.font_book, modern: m.font_modern, readable: m.font_readable };
	const FACE: Record<Font, string> = {
		book: "'Gentium Book Plus', Georgia, serif",
		modern: "'Hanken Grotesk Variable', system-ui, sans-serif",
		readable: "'Atkinson Hyperlegible Next Variable', system-ui, sans-serif"
	};
	const leadingLabel: Record<Leading, () => string> = {
		compact: m.leading_compact,
		normal: m.leading_normal,
		roomy: m.leading_roomy
	};
	const LEADING_GAP: Record<Leading, number> = { compact: 2, normal: 4, roomy: 6 };
	// Palettes only tint light and dark; elsewhere the choice waits.
	const palettesApply = $derived(appearance.applied === 'light' || appearance.applied === 'dark');
</script>

<div class="ap" class:compact>
	<fieldset>
		<legend class="ap-label">{m.appearance_brightness()}</legend>
		<div class="ap-grid three">
			{#each THEMES as t (t)}
				<label class="ap-choice">
					<input
						type="radio"
						class="sr-only"
						name="{idPrefix}-theme"
						value={t}
						checked={appearance.theme === t}
						onchange={() => setAppearance({ theme: t })}
					/>
					<span
						class="ap-page"
						class:split={t === 'auto'}
						style:--g={t === 'auto' ? LOOK.light[0] : LOOK[t][0]}
						style:--i={t === 'auto' ? LOOK.light[1] : LOOK[t][1]}
						style:--r={t === 'auto' ? LOOK.light[2] : LOOK[t][2]}
						aria-hidden="true"
					>
						{#if t === 'auto'}<span class="half" style:--g={LOOK.dark[0]}></span>{/if}
						<span class="rule"></span><span class="line"></span><span class="line short"></span>
					</span>
					<span class="ap-name">{themeLabel[t]()}</span>
				</label>
			{/each}
		</div>
	</fieldset>

	<fieldset>
		<legend class="ap-label">{m.appearance_colours()}</legend>
		<div class="ap-swatches">
			{#each PALETTES as p (p)}
				<label class="ap-swatch" title={paletteLabel[p]()}>
					<input
						type="radio"
						class="sr-only"
						name="{idPrefix}-palette"
						value={p}
						checked={appearance.palette === p}
						onchange={() => setAppearance({ palette: p })}
					/>
					<span class="dot" style:--a={SWATCH[p][0]} style:--b={SWATCH[p][1]} aria-hidden="true"></span>
					<span class={compact ? 'sr-only' : 'ap-name'}>{paletteLabel[p]()}</span>
				</label>
			{/each}
		</div>
		<p class="ap-note">
			{[compact ? paletteLabel[appearance.palette]() : '', palettesApply ? '' : m.appearance_colours_note()]
				.filter(Boolean)
				.join(' · ')}
		</p>
	</fieldset>

	<fieldset>
		<legend class="ap-label">{m.appearance_typeface()}</legend>
		<div class="ap-grid three">
			{#each FONTS as f (f)}
				<label class="ap-choice">
					<input
						type="radio"
						class="sr-only"
						name="{idPrefix}-font"
						value={f}
						checked={appearance.font === f}
						onchange={() => setAppearance({ font: f })}
					/>
					<span class="aa" style:font-family={FACE[f]} aria-hidden="true">Aa</span>
					<span class="ap-name">{fontLabel[f]()}</span>
				</label>
			{/each}
		</div>
	</fieldset>

	<div class="ap-pair">
		<fieldset>
			<legend class="ap-label" id="{idPrefix}-size-label">{m.appearance_size()}</legend>
			<div class="ap-stepper">
				<button
					type="button"
					class="tool-btn"
					aria-label={m.size_smaller()}
					disabled={appearance.size === SIZES[0]}
					onclick={() => setAppearance({ size: stepSize(appearance.size, -1) })}>A−</button
				>
				<output aria-labelledby="{idPrefix}-size-label" aria-live="polite">{SIZE_PERCENT[appearance.size]}%</output>
				<button
					type="button"
					class="tool-btn"
					aria-label={m.size_larger()}
					disabled={appearance.size === SIZES[SIZES.length - 1]}
					onclick={() => setAppearance({ size: stepSize(appearance.size, 1) })}>A+</button
				>
			</div>
		</fieldset>
		<fieldset>
			<legend class="ap-label">{m.appearance_spacing()}</legend>
			<div class="ap-seg">
				{#each LEADINGS as l (l)}
					<label class="ap-segment" title={leadingLabel[l]()}>
						<input
							type="radio"
							class="sr-only"
							name="{idPrefix}-leading"
							value={l}
							checked={appearance.leading === l}
							onchange={() => setAppearance({ leading: l })}
						/>
						<span class="lines" style:--gap="{LEADING_GAP[l]}px" aria-hidden="true"><i></i><i></i><i></i></span>
						<span class="sr-only">{leadingLabel[l]()}</span>
					</label>
				{/each}
			</div>
		</fieldset>
	</div>

	<label class="ap-toggle">
		<span>{m.appearance_motion()}</span>
		<input
			type="checkbox"
			role="switch"
			checked={appearance.motion === 'reduce'}
			onchange={(e) => setAppearance({ motion: e.currentTarget.checked ? 'reduce' : 'full' })}
		/>
	</label>

	<button type="button" class="ap-reset" onclick={resetAppearance}>{m.appearance_reset()}</button>
</div>

<style>
	.ap {
		display: grid;
		gap: 18px;
	}
	fieldset {
		border: 0;
		margin: 0;
		padding: 0;
		min-width: 0;
	}
	.ap-label {
		padding: 0;
		margin-bottom: 8px;
		font-size: 0.72rem;
		font-weight: 700;
		letter-spacing: 0.1em;
		text-transform: uppercase;
		color: var(--gold);
	}
	.ap-grid {
		display: grid;
		gap: 8px;
		grid-template-columns: repeat(3, minmax(0, 1fr));
	}
	.compact .ap-grid {
		gap: 6px;
	}
	.ap-choice {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 4px;
		padding: 6px;
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
		background: var(--surface);
		cursor: pointer;
		min-height: 44px;
	}
	.ap-choice:has(input:checked),
	.ap-segment:has(input:checked) {
		border-color: var(--accent);
		box-shadow: 0 0 0 1px var(--accent);
	}
	.ap-choice:has(input:focus-visible),
	.ap-swatch:has(input:focus-visible),
	.ap-segment:has(input:focus-visible) {
		outline: 2px solid var(--accent);
		outline-offset: 2px;
	}
	.ap-name {
		font-size: 0.78rem;
		font-weight: 600;
		text-align: center;
		line-height: 1.2;
	}
	.ap-page {
		position: relative;
		display: flex;
		flex-direction: column;
		gap: 4px;
		width: 100%;
		height: 34px;
		padding: 7px 8px;
		border-radius: 5px;
		overflow: hidden;
		background: var(--g);
		box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--i) 18%, transparent);
	}
	.ap-page .half {
		position: absolute;
		inset: 0;
		background: var(--g);
		clip-path: polygon(100% 0, 100% 100%, 0 100%);
	}
	.ap-page .rule,
	.ap-page .line {
		position: relative;
		display: block;
		height: 3px;
		border-radius: 2px;
	}
	.ap-page .rule {
		width: 35%;
		background: var(--r);
	}
	.ap-page .line {
		width: 90%;
		background: color-mix(in srgb, var(--i) 55%, transparent);
	}
	.ap-page.split .line {
		background: #8a7f70;
	}
	.ap-page .line.short {
		width: 60%;
	}
	.aa {
		font-size: 1.4rem;
		line-height: 1.1;
	}
	.ap-swatches {
		display: flex;
		flex-wrap: wrap;
		gap: 10px;
	}
	.ap .ap-swatch {
		display: flex;
		flex-direction: column;
		align-items: center;
		gap: 4px;
		cursor: pointer;
		border-radius: 999px;
	}
	.dot {
		display: block;
		width: 36px;
		height: 36px;
		border-radius: 50%;
		background: linear-gradient(135deg, var(--a) 50%, var(--b) 50%);
		box-shadow: inset 0 0 0 1px rgb(0 0 0 / 0.12);
		outline: 2px solid transparent;
		outline-offset: 2px;
	}
	.ap-swatch:has(input:checked) .dot {
		outline-color: var(--text);
	}
	.ap-note {
		margin: 6px 0 0;
		font-size: 0.78rem;
		color: var(--muted);
		min-height: 1em;
	}
	.ap-pair {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 14px;
	}
	.ap-stepper {
		display: flex;
		align-items: center;
		gap: 6px;
	}
	.ap-stepper output {
		flex: 1;
		text-align: center;
		font-weight: 600;
		font-variant-numeric: tabular-nums;
	}
	.ap-stepper button:disabled {
		opacity: 0.4;
		cursor: default;
	}
	.ap-seg {
		display: grid;
		grid-template-columns: repeat(3, minmax(0, 1fr));
		gap: 4px;
	}
	.ap-segment {
		display: grid;
		place-items: center;
		height: 40px;
		border: 1px solid var(--line);
		border-radius: var(--radius-sm);
		background: var(--surface);
		cursor: pointer;
	}
	.lines {
		display: flex;
		flex-direction: column;
		gap: var(--gap);
		width: 18px;
	}
	.lines i {
		display: block;
		height: 2px;
		border-radius: 1px;
		background: var(--text);
	}
	.ap-toggle {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		font-weight: 600;
		font-size: 0.9rem;
		cursor: pointer;
	}
	.ap-toggle input {
		appearance: none;
		position: relative;
		width: 42px;
		height: 24px;
		margin: 0;
		border-radius: 999px;
		background: var(--line-strong);
		cursor: pointer;
		transition: background var(--fast);
	}
	.ap-toggle input::after {
		content: '';
		position: absolute;
		top: 3px;
		left: 3px;
		width: 18px;
		height: 18px;
		border-radius: 50%;
		background: var(--surface);
		transition: transform var(--fast);
	}
	.ap-toggle input:checked {
		background: var(--accent);
	}
	.ap-toggle input:checked::after {
		transform: translateX(18px);
	}
	.ap-reset {
		justify-self: center;
		border: 0;
		background: none;
		color: var(--accent);
		font: inherit;
		font-size: 0.85rem;
		text-decoration: underline;
		text-underline-offset: 3px;
		cursor: pointer;
	}
</style>
