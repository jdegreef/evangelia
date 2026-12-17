<script lang="ts">
	import { page } from '$app/state';
	import { auth, signInUrl } from '$lib/auth.svelte';
	import { checkLesson, keepOnDevice } from '$lib/deviceProgress';
	import { completeLesson, type QuizResult } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';

	let {
		course,
		lesson,
		questions,
		done = false,
		onresult
	}: {
		course: string;
		lesson: string;
		questions: { prompt: string; choices: string[] }[];
		done?: boolean;
		onresult: (result: QuizResult) => void;
	} = $props();

	let answers = $state<(number | null)[]>([]);
	let result = $state<QuizResult | null>(null);
	let busy = $state(false);
	let failed = $state(false);

	$effect(() => {
		answers = questions.map(() => null);
		result = null;
	});

	const ready = $derived(answers.length === questions.length && answers.every((a) => a !== null));

	async function submit() {
		busy = true;
		failed = false;
		const given = answers.map((a) => a ?? -1);
		// Not signed in: graded but kept on this device until they sign in ($lib/deviceProgress).
		const found = auth.token ? await completeLesson(course, lesson, given) : await checkLesson(course, lesson, given);
		busy = false;
		if (!found) {
			failed = true;
			return;
		}
		if (!auth.token && found.passed) keepOnDevice(course, lesson, given);
		result = found;
		onresult(found);
	}

	function retry() {
		answers = questions.map(() => null);
		result = null;
	}
</script>

<section class="no-print mt-12 panel">
	{#if questions.length}
		<h2 class="mb-4 text-xl font-semibold">{m.lesson_quiz()}</h2>
		<ol class="space-y-6">
			{#each questions as q, i (i)}
				<li>
					<fieldset>
						<legend class="mb-2 font-medium">{i + 1}. {q.prompt}</legend>
						{#each q.choices as choice, j (j)}
							{@const verdict = result?.results[i]}
							<label
								class="mb-1 flex cursor-pointer items-start gap-2 rounded px-2 py-1"
								class:bg-green-50={verdict && verdict.answer === j}
								class:bg-red-50={verdict && !verdict.correct && answers[i] === j}
							>
								<input
									type="radio"
									name={`q${i}`}
									value={j}
									disabled={!!result}
									checked={answers[i] === j}
									onchange={() => (answers[i] = j)}
									class="mt-1"
								/>
								<span>{choice}</span>
							</label>
						{/each}
						{#if result?.results[i]}
							{@const verdict = result.results[i]}
							<p class="mt-1 text-small" class:text-green-800={verdict.correct} class:text-red-800={!verdict.correct}>
								<strong>{verdict.correct ? m.lesson_correct() : m.lesson_incorrect()}.</strong>
								{verdict.explanation}
							</p>
						{/if}
					</fieldset>
				</li>
			{/each}
		</ol>
	{/if}

	<div class="mt-6">
		{#if result}
			{#if result.passed}
				<p class="font-semibold text-green-800">
					{result.score === null ? m.lesson_finished_marked() : m.lesson_passed({ score: result.score })}
				</p>
				{#if !auth.token}
					<p class="mt-2 text-small text-muted">{m.lesson_kept_on_device()}</p>
					<a class="mt-2 inline-block font-semibold" href={signInUrl(page.url.pathname)}>{m.nav_sign_in()} <span class="flip">→</span></a>
				{/if}
			{:else}
				<p class="font-semibold text-red-800">{m.lesson_failed({ score: result.score ?? 0, mark: result.pass_mark })}</p>
				<button class="mt-3 button ghost" onclick={retry}
					>{m.lesson_try_again()}</button
				>
			{/if}
		{:else if questions.length}
			<button
				class="button disabled:opacity-50"
				disabled={!ready || busy}
				onclick={submit}>{m.lesson_check()}</button
			>
		{:else if done}
			<p class="font-semibold text-green-800">{m.lesson_finished_marked()}</p>
		{:else}
			<button class="button disabled:opacity-50" disabled={busy} onclick={submit}
				>{m.lesson_mark_done()}</button
			>
		{/if}
		{#if failed}<p class="mt-2 text-red-800">{m.lesson_error()}</p>{/if}
	</div>
</section>
