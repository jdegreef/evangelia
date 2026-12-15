<script lang="ts">
	/**
	 * "Something wrong on this page?" at the foot of every page: a short form
	 * that goes to the editors (the API's feedback app), as Ochorus's
	 * FeedbackFab. Readers are the best proofreaders of an apologetics site.
	 */
	import { page } from '$app/state';
	import { postJson } from '$lib/api';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let dialog = $state<HTMLDialogElement>();
	let kind = $state('mistake');
	let message = $state('');
	let email = $state('');
	let website = $state('');
	let phase = $state<'idle' | 'sending' | 'sent' | 'error'>('idle');
	const id = $props.id();

	function open() {
		phase = 'idle';
		dialog?.showModal();
	}

	async function send(event: SubmitEvent) {
		event.preventDefault();
		phase = 'sending';
		const result = await postJson('feedback/', {
			path: page.url.pathname,
			language: getLocale(),
			kind,
			message,
			email,
			website
		});
		if (result.status === 201) {
			phase = 'sent';
			message = '';
		} else phase = 'error';
	}
</script>

<p class="feedback-link no-print">
	<button type="button" onclick={open}>{m.feedback_link()}</button>
</p>

<dialog bind:this={dialog} class="feedback-dialog" aria-labelledby={`${id}-h`}>
	<h2 id={`${id}-h`} class="font-display text-h3">{m.feedback_title()}</h2>
	{#if phase === 'sent'}
		<p class="mt-3" role="status">{m.feedback_thanks()}</p>
		<div class="mt-4"><button type="button" class="button" onclick={() => dialog?.close()}>{m.feedback_close()}</button></div>
	{:else}
		<p class="text-small text-muted mt-1">{m.feedback_intro()}</p>
		<form class="mt-4 grid gap-3" onsubmit={send}>
			<label class="fb-field">
				<span>{m.feedback_kind()}</span>
				<select class="field" bind:value={kind}>
					<option value="mistake">{m.feedback_kind_mistake()}</option>
					<option value="answer">{m.feedback_kind_answer()}</option>
					<option value="idea">{m.feedback_kind_idea()}</option>
					<option value="other">{m.feedback_kind_other()}</option>
				</select>
			</label>
			<label class="fb-field">
				<span>{m.feedback_message()}</span>
				<textarea class="field" rows="4" required minlength="3" maxlength="2000" bind:value={message}></textarea>
			</label>
			<label class="fb-field">
				<span>{m.feedback_email()}</span>
				<input class="field" type="email" autocomplete="email" bind:value={email} />
			</label>
			<label class="sr-only" aria-hidden="true">Website<input tabindex="-1" autocomplete="off" bind:value={website} /></label>
			{#if phase === 'error'}<p class="text-small" role="alert">{m.feedback_error()}</p>{/if}
			<div class="flex flex-wrap gap-2">
				<button type="submit" class="button" disabled={phase === 'sending'}>{m.feedback_send()}</button>
				<button type="button" class="button ghost" onclick={() => dialog?.close()}>{m.feedback_close()}</button>
			</div>
		</form>
	{/if}
</dialog>

<style>
	.feedback-link {
		margin: 3rem 0 0;
		text-align: center;
	}
	.feedback-link button {
		font: inherit;
		font-size: 0.875rem;
		color: var(--muted);
		text-decoration: underline;
		background: none;
		border: 0;
		cursor: pointer;
	}
	.feedback-link button:hover {
		color: var(--accent);
	}
	.feedback-dialog {
		width: min(32rem, calc(100vw - 2rem));
		margin: auto;
		padding: 1.5rem;
		color: var(--text);
		background: var(--surface);
		border: 1px solid var(--line);
		border-radius: var(--radius-card);
		box-shadow: var(--shadow-pop);
	}
	.feedback-dialog::backdrop {
		background: rgb(0 0 0 / 0.35);
	}
	.fb-field {
		display: grid;
		gap: 0.25rem;
		font-size: 0.875rem;
		font-weight: 600;
	}
	.fb-field .field {
		width: 100%;
	}
</style>
