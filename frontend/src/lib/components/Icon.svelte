<script lang="ts" module>
	// Evangelia's section icons: one line-art set on a 24px grid, drawn with
	// the current colour (the accent where a tile sets it), 1.6px strokes and
	// round ends, as the header's own search and menu icons.
	export const ICONS = {
		// A speech bubble asking.
		questions:
			'M4.5 6.5a2.5 2.5 0 0 1 2.5-2.5h10a2.5 2.5 0 0 1 2.5 2.5v7a2.5 2.5 0 0 1-2.5 2.5H11l-4 3.5V16a2.5 2.5 0 0 1-2.5-2.5zM10 8.6a2 2 0 1 1 2.8 1.8c-.5.3-.8.7-.8 1.3M12 13.6v.1',
		// A lamp's flame: a life lit, shining for others.
		testimonies:
			'M12 3.5c1.8 2.3 3 3.8 3 5.7a3 3 0 0 1-6 0c0-1.9 1.2-3.4 3-5.7zM12 9.4v1.6M8.5 14h7l-1 6.5h-5zM6.5 20.5h11',
		// An open book with a ribbon.
		courses:
			'M12 6.5C10 5 7 4.5 4 4.8v13c3-.3 6 .2 8 1.7 2-1.5 5-2 8-1.7v-13c-3-.3-6 .2-8 1.7zM12 6.5v13M16 5.2v5l1.5-1 1.5 1V5',
		// A sprout from a sown seed.
		share:
			'M12 20.5v-8M12 12.5c0-3.5-2.5-5.5-6.5-5.5 0 3.5 2.5 5.5 6.5 5.5zM12 10.5c0-3.5 2.5-6 6.5-6 0 3.5-2.5 6-6.5 6zM7.5 20.5h9',
		articles: 'M6.5 3.5h8l3 3v14h-11zM14.5 3.5v3h3M9 10.5h6M9 13.5h6M9 16.5h4',
		guides: 'M12 20.5a8.5 8.5 0 1 0 0-17 8.5 8.5 0 0 0 0 17zM14.8 9.2l-1.6 4-4 1.6 1.6-4z',
		plans: 'M4.5 6.5h15v13h-15zM4.5 10.5h15M8.5 4v4M15.5 4v4M9 15l2 2 4-4',
		presentations: 'M3.5 5h17M5 5v9.5h14V5M12 14.5v3M8.5 20.5l3.5-3 3.5 3M8.5 11l2.5-2.5 2 2 2.5-3',
		library: 'M5 4.5v15M9 4.5v15M5 7.5h4M5 16.5h4M13 6l3.5-1 3.5 13.5-3.5 1zM3.5 19.5h17',
		about: 'M12 3.5v17M7 8.5h10',
		// The phone menu's and the tab bar's own icons.
		prayer: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z',
		friends: 'M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM3.5 19.5c.5-3 2.7-5 5.5-5s5 2 5.5 5M16 11a2.5 2.5 0 1 0 0-5M17.5 14.6c1.7.6 2.8 2.4 3 4.9',
		saved: 'M7 3.5h10v17l-5-3.6-5 3.6z',
		mail: 'M3.5 6h17v12h-17zM3.5 6.5l8.5 6.5 8.5-6.5',
		church: 'M12 3v4M10 5h4M6.5 20.5V11l5.5-4 5.5 4v9.5M3.5 20.5h17M10 20.5v-4a2 2 0 0 1 4 0v4',
		home: 'M4 10.5L12 4l8 6.5v9.5h-5.5v-6h-5v6H4z',
		search: 'M11 17.5a6.5 6.5 0 1 0 0-13 6.5 6.5 0 0 0 0 13zM16 16l4.5 4.5',
		more: 'M4 7h16M4 12h16M4 17h16',
		// The language button: a globe.
		globe: 'M12 20.5a8.5 8.5 0 1 0 0-17 8.5 8.5 0 0 0 0 17zM3.5 12h17M12 3.5c2.3 2.4 3.4 5.2 3.4 8.5s-1.1 6.1-3.4 8.5c-2.3-2.4-3.4-5.2-3.4-8.5s1.1-6.1 3.4-8.5z'
	} as const;
	export type IconName = keyof typeof ICONS;
</script>

<script lang="ts">
	let { name, size = 24 }: { name: IconName; size?: number } = $props();
</script>

<svg
	class="icon"
	width={size}
	height={size}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.6"
	stroke-linecap="round"
	stroke-linejoin="round"
	aria-hidden="true"><path d={ICONS[name]} /></svg
>
