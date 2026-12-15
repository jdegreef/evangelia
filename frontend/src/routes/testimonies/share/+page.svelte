<script lang="ts">
	import { submitTestimony } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';
	import { CATEGORIES } from '$lib/testimonies';

	let form = $state({
		name: '',
		email: '',
		phone: '',
		country: '',
		category: '',
		title: '',
		story: '',
		media_url: '',
		church: '',
		consent_publish: false,
		consent_contact: true,
		anonymous: false,
		at_risk: false,
		website: ''
	});
	let phase = $state<'idle' | 'sending' | 'sent' | 'error'>('idle');

	async function send(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		try {
			await submitTestimony({ ...form, language: getLocale() });
			phase = 'sent';
		} catch {
			phase = 'error';
		}
	}

	const input = 'mt-1 w-full rounded border border-ink/20 bg-white px-3 py-2';
	const label = 'block text-sm font-medium';
</script>

<svelte:head>
	<title>{m.share_story_title()} · {m.site_name()}</title>
	<meta name="description" content={m.story_cta_body()} />
</svelte:head>

<div class="mx-auto max-w-2xl">
	<h1 class="font-serif text-4xl font-semibold">{m.share_story_title()}</h1>
	<p class="mt-3 text-lg text-ink/80">{m.share_story_intro()}</p>

	{#if phase === 'sent'}
		<p class="mt-8 rounded-lg bg-white p-6 text-lg" role="status">{m.form_thanks()}</p>
	{:else}
		<form class="mt-8 space-y-5" onsubmit={send}>
			<label class={label}>{m.form_name()} <input class={input} bind:value={form.name} required maxlength="120" /></label>
			<div class="grid gap-5 sm:grid-cols-2">
				<label class={label}
					>{m.form_email()} <input class={input} type="email" bind:value={form.email} maxlength="254" required={form.consent_contact && !form.phone} /></label
				>
				<label class={label}>{m.form_phone()} <input class={input} bind:value={form.phone} maxlength="40" /></label>
			</div>
			<p class="-mt-3 text-xs text-ink/60">{m.form_contact_help()}</p>
			<div class="grid gap-5 sm:grid-cols-2">
				<label class={label}>{m.form_country()} <input class={input} bind:value={form.country} maxlength="80" /></label>
				<label class={label}
					>{m.form_category()}
					<select class={input} bind:value={form.category}>
						<option value=""></option>
						{#each CATEGORIES as [value, text] (value)}<option {value}>{text()}</option>{/each}
					</select>
				</label>
			</div>
			<label class={label}>{m.form_title()} <input class={input} bind:value={form.title} maxlength="200" /></label>
			<label class={label}
				>{m.form_story()}
				<span class="block text-xs font-normal text-ink/60">{m.form_story_help()}</span>
				<textarea class="{input} min-h-64" bind:value={form.story} required maxlength="20000"></textarea>
			</label>
			<label class={label}
				>{m.form_media()} <input class={input} type="url" bind:value={form.media_url} maxlength="200" /></label
			>
			<label class={label}>{m.form_church()} <input class={input} bind:value={form.church} maxlength="200" /></label>
			<!-- Left empty by people; bots fill it in. -->
			<input class="hidden" tabindex="-1" autocomplete="off" aria-hidden="true" bind:value={form.website} />

			<fieldset class="space-y-2">
				<label class="flex gap-2"
					><input type="checkbox" bind:checked={form.consent_publish} required /> {m.form_consent_publish()}</label
				>
				<label class="flex gap-2"><input type="checkbox" bind:checked={form.consent_contact} /> {m.form_consent_contact()}</label>
				<label class="flex gap-2"><input type="checkbox" bind:checked={form.anonymous} /> {m.form_anonymous()}</label>
				<label class="flex gap-2"><input type="checkbox" bind:checked={form.at_risk} /> {m.form_at_risk()}</label>
			</fieldset>
			<p class="text-sm text-ink/60">{m.form_privacy()}</p>

			{#if phase === 'error'}<p class="text-accent" role="alert">{m.form_error()}</p>{/if}
			<button class="rounded-lg bg-accent px-5 py-3 text-white disabled:opacity-60" disabled={phase === 'sending'}
				>{phase === 'sending' ? m.form_sending() : m.form_submit()}</button
			>
		</form>
	{/if}
</div>
