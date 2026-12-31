<script lang="ts">
	/**
	 * "Write to us" on /follow/: a message to a real person, who writes back by
	 * email (POST /api/connect/, docs/connect.md). It shows only once the API
	 * says someone is in place to answer in this language.
	 */
	import { onMount } from 'svelte';
	import { postJson } from '$lib/api';
	import { ABOUT, connectOpen, type About } from '$lib/connect';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	const words: Record<About, () => string> = {
		decided: m.follow_about_decided,
		questions: m.follow_about_questions,
		church: m.follow_about_church,
		other: m.follow_about_other
	};
	let open = $state(false);
	let form = $state({ about: 'decided' as About, name: '', email: '', place: '', message: '', consent: false, website: '' });
	let phase = $state<'idle' | 'sending' | 'sent' | 'error'>('idle');

	onMount(async () => {
		open = await connectOpen(getLocale());
	});

	async function send(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const result = await postJson('connect/', { ...form, language: getLocale() });
		phase = result.status === 201 ? 'sent' : 'error';
	}
</script>

{#if open}
	<section class="panel mt-6 no-print" aria-labelledby="connect-form">
		<h3 id="connect-form" class="font-display text-h3">{m.follow_form_title()}</h3>
		{#if phase === 'sent'}
			<p class="mt-3" role="status">{m.follow_form_thanks()}</p>
		{:else}
			<p class="mt-2">{m.follow_form_text()}</p>
			<p class="help mt-2">
				{m.follow_form_urgent()} <a href="https://findahelpline.com/" rel="noopener">findahelpline.com</a>
			</p>
			<form class="connect-form mt-5" onsubmit={send}>
				<label>
					<span>{m.follow_form_about()}</span>
					<select class="field" bind:value={form.about}>
						{#each ABOUT as about (about)}<option value={about}>{words[about]()}</option>{/each}
					</select>
				</label>
				<div class="grid gap-5 sm:grid-cols-2">
					<label
						><span>{m.follow_form_name()}</span><input
							class="field"
							autocomplete="given-name"
							required
							maxlength="120"
							bind:value={form.name}
						/></label
					>
					<label
						><span>{m.follow_form_email()}</span><input
							class="field"
							type="email"
							autocomplete="email"
							required
							maxlength="254"
							bind:value={form.email}
						/></label
					>
				</div>
				<label><span>{m.follow_form_place()}</span><input class="field" maxlength="200" bind:value={form.place} /></label>
				<label>
					<span>{m.follow_form_message()}</span>
					<textarea class="field" rows="4" maxlength="4000" bind:value={form.message}></textarea>
				</label>
				<p class="help">{m.follow_form_privacy()}</p>
				<p class="help">{m.follow_form_young()}</p>
				<label class="check"><input type="checkbox" required bind:checked={form.consent} /> <span>{m.follow_form_consent()}</span></label>
				<!-- Left empty by people; bots fill it in. -->
				<label class="sr-only" aria-hidden="true">Website<input tabindex="-1" autocomplete="off" bind:value={form.website} /></label>
				{#if phase === 'error'}<p class="text-accent" role="alert">{m.follow_form_error()}</p>{/if}
				<div>
					<button class="button" disabled={phase === 'sending'}>{phase === 'sending' ? m.form_sending() : m.follow_form_send()}</button>
				</div>
			</form>
		{/if}
	</section>
{/if}

<style>
	.connect-form {
		display: grid;
		gap: 1.25rem;
	}
	.connect-form label:not(.check) {
		display: grid;
		gap: 0.25rem;
		font-weight: 600;
		font-size: 0.875rem;
	}
	.connect-form .field {
		width: 100%;
	}
	.help {
		font-size: 0.875rem;
		color: var(--muted);
	}
	.check {
		display: flex;
		align-items: baseline;
		gap: 0.5rem;
	}
</style>
