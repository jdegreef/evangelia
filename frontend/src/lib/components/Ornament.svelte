<!-- The family's printed-book divider: two hairlines and a small gold
     lozenge between them, in the tokens' colours. -->
<script lang="ts">
	let { align = 'center' }: { align?: 'center' | 'start' } = $props();
</script>

<div class="ornament" class:start={align === 'start'} aria-hidden="true">
	<svg width="72" height="14" viewBox="0 0 72 14">
		<path class="rule" d="M0 7h26M46 7h26" />
		<path class="leaf" d="M36 1.5l5 5.5-5 5.5-5-5.5z" />
		<circle class="dot" cx="29" cy="7" r="1.2" />
		<circle class="dot" cx="43" cy="7" r="1.2" />
	</svg>
</div>
