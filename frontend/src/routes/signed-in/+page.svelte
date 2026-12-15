<script lang="ts">
	import Seo from '$lib/components/Seo.svelte';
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

<Seo noindex />
<p class="text-center text-lg">{failed ? m.sign_in_failed() : m.signing_in()}</p>
