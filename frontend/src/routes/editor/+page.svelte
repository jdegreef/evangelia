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
	<header class="page-head">
		<h1>{m.editor_title()}</h1>
		<p class="dek">{m.editor_intro()}</p>
	</header>

	{#if !auth.token}
		<p>{m.editor_sign_in()}</p>
		<a class="button mt-3" href={signInUrl('/editor/')}>{m.nav_sign_in()}</a>
	{:else if staff === false}
		<p>{m.editor_not_staff()}</p>
	{:else}
		<form method="POST" action={`${API_BASE_URL}/api/editorial/sign-in/`}>
			<input type="hidden" name="token" value={auth.token} />
			<button class="button">{m.editor_open()} →</button>
		</form>
	{/if}
</div>
