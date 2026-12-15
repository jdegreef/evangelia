<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { readHandoff, redeem } from '$lib/auth.svelte';
	import { m } from '$lib/paraglide/messages';

	let failed = $state(false);

	onMount(async () => {
		const handoff = readHandoff(window.location.hash);
		history.replaceState(null, '', window.location.pathname); // drop the code from the address bar
		if (handoff && (await redeem(handoff.code).catch(() => false))) {
			await goto(handoff.to, { replaceState: true });
		} else {
			failed = true;
		}
	});
</script>

<svelte:head><meta name="robots" content="noindex" /></svelte:head>
<p class="py-24 text-center text-h3 text-muted">{failed ? m.sign_in_failed() : m.signing_in()}</p>
