<script lang="ts">
	// Sign up for the weekly email. The API sends a confirmation link; nobody
	// is on the list until they click it.
	import { postJson } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { compact = false }: { compact?: boolean } = $props();
	const id = $derived(compact ? 'newsletter-footer' : 'newsletter');

	let email = $state('');
	let phase = $state<'idle' | 'sending' | 'check_email' | 'bad_email' | 'closed' | 'error'>('idle');

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const { status, code } = await postJson('newsletter/subscribe/', { email, language: getLocale() });
		if (status === 202) phase = 'check_email';
		else if (code === 'bad_email') phase = 'bad_email';
		else if (code === 'closed') phase = 'closed';
		else phase = 'error';
	}
</script>

<section class="signup" class:compact aria-labelledby={`${id}-heading`}>
	<h2 id={`${id}-heading`} class={compact ? 'signup-title' : 'sr-only'}>{m.newsletter_title()}</h2>
	{#if compact}<p class="signup-pitch">{m.newsletter_pitch()}</p>{/if}
	{#if phase === 'check_email'}
		<p class="signup-note signup-ok" role="status">{m.newsletter_check_email()}</p>
	{:else}
		<form class="field-row" onsubmit={submit}>
			<label class="sr-only" for={`${id}-email`}>{m.newsletter_email()}</label>
			<input
				id={`${id}-email`}
				class="field"
				type="email"
				required
				autocomplete="email"
				placeholder={m.newsletter_email()}
				bind:value={email}
			/>
			<button type="submit" class="button" disabled={phase === 'sending'}>{m.newsletter_subscribe()}</button>
		</form>
		{#if phase === 'bad_email'}<p class="signup-note signup-error" role="alert">{m.newsletter_bad_email()}</p>{/if}
		{#if phase === 'closed'}<p class="signup-note" role="status">{m.newsletter_closed()}</p>{/if}
		{#if phase === 'error'}<p class="signup-note signup-error" role="alert">{m.newsletter_error()}</p>{/if}
		<p class="signup-privacy">{m.newsletter_privacy()}</p>
	{/if}
</section>
