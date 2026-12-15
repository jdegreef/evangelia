<script lang="ts">
	// An empty list, said kindly: a quiet lamp and the message.
	import { m } from '$lib/paraglide/messages';
	import Icon from './Icon.svelte';

	let { text = m.empty_list() }: { text?: string } = $props();
</script>

<div class="empty-state">
	<span class="empty-badge"><Icon name="testimonies" size={26} /></span>
	<p>{text}</p>
</div>
