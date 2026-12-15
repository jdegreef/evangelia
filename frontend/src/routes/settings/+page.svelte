<script lang="ts">
	/**
	 * Appearance settings: the same choices as the header's Aa panel, with room
	 * to see them. Kept on this device ($lib/appearance.svelte).
	 */
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import AppearanceControls from '$lib/components/AppearanceControls.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';
</script>

<Seo title={m.settings_title()} description={m.settings_intro()} noindex />
<PageHead title={m.settings_title()} dek={m.settings_intro()} />

<div class="settings">
	<section class="card settings-controls" aria-label={m.appearance_title()}>
		<AppearanceControls idPrefix="page" />
	</section>
	<section class="settings-preview" aria-labelledby="preview-label">
		<p class="eyebrow" id="preview-label">{m.settings_preview()}</p>
		<article class="card">
			<p class="eyebrow">{m.nav_questions()}</p>
			<h2>{m.settings_preview_heading()}</h2>
			<p class="dek">{m.site_tagline()}</p>
			<div class="reading"><p>{m.home_sub()}</p></div>
			<div class="preview-actions">
				<a class="button" href={localizeHref('/questions/')}>{m.nav_questions()}</a>
				<a class="button ghost" href={localizeHref('/style-guide/')}>{m.style_guide_title()}</a>
			</div>
		</article>
	</section>
</div>

<style>
	.settings {
		display: grid;
		grid-template-columns: minmax(0, 420px) minmax(0, 1fr);
		gap: 32px;
		align-items: start;
		margin-bottom: 48px;
	}
	.settings-controls {
		padding: 22px;
	}
	.settings-preview {
		position: sticky;
		top: calc(var(--header-h) + 16px);
	}
	.settings-preview .card {
		display: grid;
		gap: 12px;
		padding: 28px;
	}
	.settings-preview h2 {
		margin: 0;
		font-size: var(--text-h1);
	}
	.preview-actions {
		display: flex;
		flex-wrap: wrap;
		gap: 10px;
	}
	@media (max-width: 820px) {
		.settings {
			grid-template-columns: 1fr;
		}
		.settings-preview {
			position: static;
		}
	}
</style>
