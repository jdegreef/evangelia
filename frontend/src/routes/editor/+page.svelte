<script lang="ts">
	import { onMount } from 'svelte';
	import { auth, restore, signInUrl } from '$lib/auth.svelte';
	import { API_BASE_URL } from '$lib/config';
	import { authed } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';

	// Who may open the admin is decided by the API (backend/editorial/views.py);
	// this page only posts the Open Word Bible token there.
	let staff = $state<boolean | null>(null);
	onMount(async () => {
		restore();
		const me = await authed<{ is_staff: boolean }>('me/');
		staff = me ? me.is_staff : null;
	});
</script>

<svelte:head>
	<title>{m.editor_title()} · {m.site_name()}</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<div class="mx-auto max-w-xl">
	<h1 class="font-serif text-4xl font-semibold">{m.editor_title()}</h1>
	<p class="mt-4 text-lg text-ink/80">{m.editor_intro()}</p>

	{#if !auth.token}
		<p class="mt-6">{m.editor_sign_in()}</p>
		<a class="mt-3 inline-block rounded-lg bg-accent px-5 py-2 text-white" href={signInUrl('/editor/')}>{m.nav_sign_in()}</a>
	{:else if staff === false}
		<p class="mt-6">{m.editor_not_staff()}</p>
	{:else}
		<form method="POST" action={`${API_BASE_URL}/api/editorial/sign-in/`} class="mt-6">
			<input type="hidden" name="token" value={auth.token} />
			<button class="rounded-lg bg-accent px-5 py-2 text-white">{m.editor_open()} →</button>
		</form>
	{/if}
</div>
