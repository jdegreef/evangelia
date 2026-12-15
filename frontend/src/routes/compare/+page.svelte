<script lang="ts">
	import StudyIndex from '$lib/components/apologetics/StudyIndex.svelte';

	let { data } = $props();
</script>

<StudyIndex section={data.section} studies={data.studies} />
