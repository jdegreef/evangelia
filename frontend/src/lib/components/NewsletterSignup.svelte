<script lang="ts">
	// Sign up for the weekly email. The API sends a confirmation link; nobody
	// is on the list until they click it.
	import { apiPost } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let { compact = false }: { compact?: boolean } = $props();
	const id = $derived(compact ? 'newsletter-footer' : 'newsletter');

	let email = $state('');
	let phase = $state<'idle' | 'sending' | 'check_email' | 'bad_email' | 'closed' | 'error'>('idle');

	async function submit(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const { status, code } = await apiPost('newsletter/subscribe/', { email, language: getLocale() });
		if (status === 202) phase = 'check_email';
		else if (code === 'bad_email') phase = 'bad_email';
		else if (code === 'closed') phase = 'closed';
		else phase = 'error';
	}
</script>

<section class={compact ? 'mx-auto max-w-md px-4 text-left' : 'max-w-xl'} aria-labelledby={`${id}-heading`}>
	<h2 id={`${id}-heading`} class={compact ? 'font-semibold text-ink' : 'sr-only'}>{m.newsletter_title()}</h2>
	{#if compact}<p class="mt-1">{m.newsletter_pitch()}</p>{/if}
	{#if phase === 'check_email'}
		<p class="mt-3 font-semibold text-accent" role="status">{m.newsletter_check_email()}</p>
	{:else}
		<form class="mt-3 flex flex-wrap gap-2" onsubmit={submit}>
			<label class="sr-only" for={`${id}-email`}>{m.newsletter_email()}</label>
			<input
				id={`${id}-email`}
				type="email"
				required
				autocomplete="email"
				placeholder={m.newsletter_email()}
				bind:value={email}
				class="min-w-0 flex-1 rounded-md border border-ink/20 bg-white px-3 py-2 text-ink"
			/>
			<button type="submit" disabled={phase === 'sending'} class="rounded-md bg-accent px-4 py-2 text-white disabled:opacity-60">
				{m.newsletter_subscribe()}
			</button>
		</form>
		{#if phase === 'bad_email'}<p class="mt-2 text-accent" role="alert">{m.newsletter_bad_email()}</p>{/if}
		{#if phase === 'closed'}<p class="mt-2" role="status">{m.newsletter_closed()}</p>{/if}
		{#if phase === 'error'}<p class="mt-2 text-accent" role="alert">{m.newsletter_error()}</p>{/if}
		<p class="mt-2 text-xs text-ink/50">{m.newsletter_privacy()}</p>
	{/if}
</section>
