<script lang="ts">
	/**
	 * "Share your story": a reader's testimony, told in the three parts a
	 * published testimony has (before, the turning point, after), or a request
	 * to tell it in a call. Saved privately for editors (docs/testimonies.md).
	 */
	import Seo from '$lib/components/Seo.svelte';
	import PageHead from '$lib/components/PageHead.svelte';
	import { submitTestimony } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale, localizeHref } from '$lib/paraglide/runtime';
	import { CATEGORIES } from '$lib/testimonies';

	let form = $state({
		name: '',
		email: '',
		phone: '',
		country: '',
		category: '',
		title: '',
		before: '',
		turning_point: '',
		after: '',
		key_verse: '',
		prefers_call: false,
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

	const steps = [m.share_how_1, m.share_how_2, m.share_how_3, m.share_how_4];
	const tips = [m.share_tip_1, m.share_tip_2, m.share_tip_3, m.share_tip_4];
	const input = 'mt-1 w-full rounded-sm border border-line bg-surface px-3 py-2 text-text';
	const label = 'block text-small font-semibold';
	const help = 'block text-small font-normal text-muted';
</script>

<Seo title={m.share_story_title()} description={m.story_cta_body()} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.share_story_title()} dek={m.share_story_intro()} />

	{#if phase === 'sent'}
		<p class="panel" role="status">{form.prefers_call ? m.share_thanks_call() : m.form_thanks()}</p>
	{:else}
		<section class="panel" aria-labelledby="how">
			<h2 id="how" class="panel-label">{m.share_how_title()}</h2>
			<ol class="steps">
				{#each steps as step, i (i)}<li>{step()}</li>{/each}
			</ol>
		</section>

		<form class="mt-10 space-y-5" onsubmit={send}>
			<label class={label}>{m.form_name()} <input class={input} bind:value={form.name} required maxlength="120" /></label>
			<div class="grid gap-5 sm:grid-cols-2">
				<label class={label}
					>{m.form_email()}
					<input class={input} type="email" bind:value={form.email} maxlength="254" required={(form.consent_contact || form.prefers_call) && !form.phone} /></label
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

			<label class="flex gap-2 font-semibold"><input type="checkbox" bind:checked={form.prefers_call} /> {m.share_prefers_call()}</label>

			<fieldset class="space-y-5">
				<legend class="font-serif text-2xl font-semibold">{m.form_story()}</legend>
				{#if form.prefers_call}<p class="text-small text-muted">{m.share_call_help()}</p>{/if}
				<label class={label}>{m.form_title()} <input class={input} bind:value={form.title} maxlength="200" /></label>
				<label class={label}
					>{m.share_before()} <span class={help}>{m.share_before_help()}</span>
					<textarea class="{input} min-h-32" bind:value={form.before} maxlength="8000"></textarea>
				</label>
				<label class={label}
					>{m.share_turning()} <span class={help}>{m.share_turning_help()}</span>
					<textarea class="{input} min-h-48" bind:value={form.turning_point} required={!form.prefers_call} maxlength="8000"
					></textarea>
				</label>
				<label class={label}
					>{m.share_after()} <span class={help}>{m.share_after_help()}</span>
					<textarea class="{input} min-h-32" bind:value={form.after} maxlength="8000"></textarea>
				</label>
				<label class={label}
					>{m.share_verse()} <span class={help}>{m.share_verse_help()}</span>
					<input class={input} bind:value={form.key_verse} maxlength="80" />
				</label>
			</fieldset>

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
			<p class="text-small text-muted">{m.form_privacy()} {m.share_withdraw()}</p>

			{#if phase === 'error'}<p class="text-accent" role="alert">{m.form_error()}</p>{/if}
			<button class="button disabled:opacity-60" disabled={phase === 'sending'}
				>{phase === 'sending' ? m.form_sending() : m.form_submit()}</button
			>
		</form>

		<section class="mt-12" aria-labelledby="tips">
			<h2 id="tips" class="font-serif text-2xl font-semibold">{m.share_tips_title()}</h2>
			<ul class="tips">
				{#each tips as tip, i (i)}<li>{tip()}</li>{/each}
			</ul>
		</section>

		<aside class="panel no-print mt-12">
			<h2 class="panel-label">{m.kit_cta_title()}</h2>
			<p>{m.kit_cta_body()}</p>
			<a class="button mt-4" href={localizeHref('/testimonies/share/church/')}>{m.kit_cta_button()}</a>
		</aside>
	{/if}
</div>

<style>
	.steps,
	.tips {
		margin: 0.5rem 0 0;
		padding-inline-start: 1.25rem;
		display: grid;
		gap: 0.5rem;
	}
	.steps {
		list-style: decimal;
	}
	.tips {
		list-style: disc;
	}
</style>
