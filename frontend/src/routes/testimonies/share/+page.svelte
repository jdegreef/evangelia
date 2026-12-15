<script lang="ts">
	import PageHead from '$lib/components/PageHead.svelte';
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

	const input = 'mt-1 w-full rounded-sm border border-line bg-surface px-3 py-2 text-text';
	const label = 'block text-small font-semibold';
</script>

<svelte:head>
	<title>{m.share_story_title()} · {m.site_name()}</title>
	<meta name="description" content={m.story_cta_body()} />
</svelte:head>

<div class="mx-auto max-w-2xl">
	<PageHead title={m.share_story_title()} dek={m.share_story_intro()} />

	{#if phase === 'sent'}
		<p class="panel" role="status">{m.form_thanks()}</p>
	{:else}
		<form class="space-y-5" onsubmit={send}>
			<label class={label}>{m.form_name()} <input class={input} bind:value={form.name} required maxlength="120" /></label>
			<div class="grid gap-5 sm:grid-cols-2">
				<label class={label}
					>{m.form_email()} <input class={input} type="email" bind:value={form.email} maxlength="254" required={form.consent_contact && !form.phone} /></label
				>
				<label class={label}>{m.form_phone()} <input class={input} bind:value={form.phone} maxlength="40" /></label>
			</div>
			<p class="-mt-3 text-small text-muted">{m.form_contact_help()}</p>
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
				<span class="block text-small font-normal text-muted">{m.form_story_help()}</span>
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
			<p class="text-small text-muted">{m.form_privacy()}</p>

			{#if phase === 'error'}<p class="text-accent" role="alert">{m.form_error()}</p>{/if}
			<button class="button disabled:opacity-60" disabled={phase === 'sending'}
				>{phase === 'sending' ? m.form_sending() : m.form_submit()}</button
			>
		</form>
	{/if}
</div>
