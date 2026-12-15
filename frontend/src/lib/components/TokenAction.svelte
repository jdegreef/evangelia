<script lang="ts">
	// Confirm or unsubscribe with the token from an email link (?token=...).
	import { browser } from '$app/environment';
	import { page } from '$app/state';
	import { apiPost } from '$lib/api';
	import { m } from '$lib/paraglide/messages';

	let { action, done }: { action: 'confirm' | 'unsubscribe'; done: string } = $props();
	let phase = $state<'working' | 'done' | 'bad' | 'error'>('working');

	$effect(() => {
		if (!browser) return;
		const token = page.url.searchParams.get('token') ?? '';
		if (!token) {
			phase = 'bad';
			return;
		}
		apiPost(`newsletter/${action}/`, { token }).then(({ status }) => {
			phase = status === 200 ? 'done' : status === 404 ? 'bad' : 'error';
		});
	});
</script>

<p class="text-lg" role="status">
	{#if phase === 'working'}{m.newsletter_working()}{:else if phase === 'done'}{done}{:else if phase === 'bad'}{m.newsletter_bad_link()}{:else}{m.newsletter_error()}{/if}
</p>
