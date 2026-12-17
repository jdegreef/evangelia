<script lang="ts">
	/**
	 * The testimony outreach kit for churches and ministries: how to gather
	 * stories, the interview questions and a consent form, all printable.
	 * The editors' version, with outreach messages, is docs/testimony-outreach.md.
	 */
	import PageHead from '$lib/components/PageHead.svelte';
	import Seo from '$lib/components/Seo.svelte';
	import { m } from '$lib/paraglide/messages';
	import { localizeHref } from '$lib/paraglide/runtime';

	const steps = [m.kit_step_1, m.kit_step_2, m.kit_step_3, m.kit_step_4, m.kit_step_5];
	const groups = [
		{ title: m.kit_q_before, questions: [m.kit_q_1, m.kit_q_2, m.kit_q_3] },
		{ title: m.kit_q_turning, questions: [m.kit_q_4, m.kit_q_5, m.kit_q_6, m.kit_q_7] },
		{ title: m.kit_q_after, questions: [m.kit_q_8, m.kit_q_9, m.kit_q_10] },
		{ title: m.kit_q_check, questions: [m.kit_q_11, m.kit_q_12] }
	];
	const consent = [m.kit_consent_1, m.kit_consent_2, m.kit_consent_3, m.kit_consent_4, m.kit_consent_5, m.kit_consent_6];
	const blanks = [m.kit_blank_name, m.kit_blank_contact, m.kit_blank_church, m.kit_blank_signature, m.kit_blank_date];
</script>

<Seo title={m.kit_title()} description={m.kit_intro()} />

<div class="mx-auto max-w-2xl">
	<PageHead title={m.kit_title()} dek={m.kit_intro()} />

	<p class="no-print flex flex-wrap gap-2">
		<button type="button" class="button" onclick={() => window.print()}>{m.kit_print()}</button>
		<a class="button ghost" href={localizeHref('/testimonies/share/')}>{m.story_cta_button()}</a>
	</p>

	<section class="kit-section" aria-labelledby="kit-how">
		<h2 id="kit-how">{m.kit_how_title()}</h2>
		<ol class="numbered">
			{#each steps as step, i (i)}<li>{step()}</li>{/each}
		</ol>
	</section>

	<section class="kit-section" aria-labelledby="kit-ask">
		<h2 id="kit-ask">{m.kit_announce_title()}</h2>
		<blockquote class="panel">{m.kit_announce()}</blockquote>
	</section>

	<section class="kit-section page-break" aria-labelledby="kit-questions">
		<h2 id="kit-questions">{m.kit_questions_title()}</h2>
		<p class="text-muted">{m.kit_questions_intro()}</p>
		{#each groups as group, g (g)}
			<h3>{group.title()}</h3>
			<ol class="numbered" start={groups.slice(0, g).reduce((n, x) => n + x.questions.length, 1)}>
				{#each group.questions as q, i (i)}<li>{q()}</li>{/each}
			</ol>
		{/each}
		<p class="text-small text-muted mt-4">{m.kit_questions_care()}</p>
	</section>

	<section class="kit-section page-break" aria-labelledby="kit-consent">
		<h2 id="kit-consent">{m.kit_consent_title()}</h2>
		<p>{m.kit_consent_intro()}</p>
		<ul class="boxes">
			{#each consent as line, i (i)}<li>{line()}</li>{/each}
		</ul>
		<dl class="blanks">
			{#each blanks as blank, i (i)}<div><dt>{blank()}</dt><dd></dd></div>{/each}
		</dl>
		<p class="text-small text-muted mt-4">{m.kit_consent_minor()}</p>
	</section>
</div>

<style>
	.kit-section {
		margin-top: 2.5rem;
	}
	.kit-section h2 {
		font-family: var(--font-display);
		font-size: 1.5rem;
		font-weight: 600;
	}
	.kit-section h3 {
		margin-top: 1.25rem;
		font-weight: 700;
	}
	.numbered {
		margin: 0.5rem 0 0;
		padding-inline-start: 1.25rem;
		list-style: decimal;
		display: grid;
		gap: 0.5rem;
	}
	.kit-section blockquote {
		margin: 0.75rem 0 0;
		font-family: var(--font-serif);
	}
	.boxes {
		margin: 1rem 0 0;
		padding: 0;
		list-style: none;
		display: grid;
		gap: 0.75rem;
	}
	.boxes li {
		position: relative;
		padding-inline-start: 2rem;
	}
	.boxes li::before {
		content: '';
		position: absolute;
		inset-inline-start: 0;
		top: 0.15rem;
		width: 1.1rem;
		height: 1.1rem;
		border: 1.5px solid var(--text);
		border-radius: 3px;
	}
	.blanks {
		margin-top: 1.5rem;
		display: grid;
		gap: 1.25rem;
	}
	.blanks div {
		display: flex;
		align-items: flex-end;
		gap: 0.75rem;
	}
	.blanks dt {
		flex: none;
		font-weight: 600;
	}
	.blanks dd {
		flex: 1;
		margin: 0;
		border-bottom: 1px solid var(--text);
		min-height: 1.5rem;
	}
	@media print {
		.page-break {
			break-before: page;
		}
	}
</style>
