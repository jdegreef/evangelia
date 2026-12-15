<script lang="ts">
	import { onMount } from 'svelte';
	import { getCertificate, type Certificate } from '$lib/learn';
	import { m } from '$lib/paraglide/messages';
	import { getLocale } from '$lib/paraglide/runtime';

	let cert = $state<Certificate | null>(null);
	let missing = $state(false);

	onMount(async () => {
		const code = new URLSearchParams(window.location.search).get('code') ?? '';
		cert = code ? await getCertificate(code) : null;
		missing = !cert;
	});

	const date = $derived(
		cert ? new Date(cert.issued_at).toLocaleDateString(getLocale(), { year: 'numeric', month: 'long', day: 'numeric' }) : ''
	);
	const here = $derived(typeof window === 'undefined' ? '' : window.location.href);
</script>

<svelte:head>
	<title>{m.certificate_title()} · {m.site_name()}</title>
	<meta name="robots" content="noindex" />
	<style>
		@media print {
			@page {
				size: landscape;
				margin: 1cm;
			}
		}
	</style>
</svelte:head>

{#if cert}
	<div class="certificate mx-auto max-w-3xl rounded-lg border-8 border-double border-accent/60 bg-white px-8 py-14 text-center">
		<p class="text-sm tracking-[0.3em] text-ink/60 uppercase">{m.site_name()}</p>
		<h1 class="mt-4 font-serif text-4xl font-semibold text-accent">{m.certificate_title()}</h1>
		<p class="mt-10 text-ink/70">{m.certificate_presented()}</p>
		<p class="mt-2 font-serif text-4xl">{cert.name}</p>
		<p class="mt-6 text-ink/70">{m.certificate_completed()}</p>
		<p class="mt-2 font-serif text-2xl font-semibold">{cert.course.title}</p>
		<p class="mt-10 text-ink/70">{m.certificate_issued({ date })}</p>
		<p class="mt-6 text-xs text-ink/50">
			{m.certificate_code({ code: cert.code })} · {m.certificate_verify()}
			<span class="break-all">{here}</span>
		</p>
	</div>
	<p class="no-print mt-6 text-center">
		<button class="rounded-lg bg-accent px-5 py-2 text-white" onclick={() => window.print()}>{m.certificate_print()}</button>
	</p>
{:else if missing}
	<p class="text-center text-lg">{m.certificate_not_found()}</p>
{:else}
	<p class="text-center text-ink/60">{m.certificate_loading()}</p>
{/if}
