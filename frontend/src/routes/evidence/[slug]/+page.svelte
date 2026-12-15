<script lang="ts">
	import StudyPage from '$lib/components/apologetics/StudyPage.svelte';

	let { data } = $props();
</script>

<StudyPage study={data.study} passages={data.passages} />
