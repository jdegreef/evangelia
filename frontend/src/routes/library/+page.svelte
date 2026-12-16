<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import Icon from '$lib/components/Icon.svelte';
	import { OCHORUS_URL } from '$lib/config';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	const ochorus = $derived(getLocale() === 'en' ? `${OCHORUS_URL}/` : `${OCHORUS_URL}/${getLocale()}/`);
</script>

<Seo title={m.library_title()} description={m.library_intro()} />
<PageHead title={m.library_title()} dek={m.library_intro()} />
<a class="card library-card" href={ochorus}>
	<span class="icon-badge"><Icon name="library" size={22} /></span>
	<span class="library-text">
		<span class="card-title">Ochorus</span>
		<span class="card-summary">{m.library_card_text()}</span>
	</span>
	<span class="button">{m.library_link()} <span class="flip">→</span></span>
</a>

<style>
	.library-card {
		display: flex !important;
		flex-direction: row !important;
		flex-wrap: wrap;
		align-items: center;
		gap: 16px;
		max-width: 46rem;
	}
	.library-text {
		display: grid;
		gap: 4px;
		flex: 1;
		min-width: 14rem;
	}
</style>
