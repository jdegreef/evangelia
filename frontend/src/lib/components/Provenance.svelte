<script lang="ts">
	// Who checked a page and how it came to be in this language: the reviewer
	// once a named person has reviewed it, and a note when an editor's text was
	// translated with AI. The site never claims a review that did not happen.
	import { formatFullDate } from '$lib/dates';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let {
		reviewedBy = '',
		reviewedAt = null,
		aiTranslated = false
	}: { reviewedBy?: string; reviewedAt?: string | null; aiTranslated?: boolean } = $props();
</script>

{#if reviewedBy || aiTranslated}
	<p class="reading-meta">
		{#if reviewedBy}{m.reviewed_by({ name: reviewedBy })}{#if reviewedAt}, <time datetime={reviewedAt}>{formatFullDate(reviewedAt, getLocale())}</time>{/if}{/if}{#if reviewedBy && aiTranslated}&ensp;·&ensp;{/if}{#if aiTranslated}{m.ai_translated()}{/if}
	</p>
{/if}
