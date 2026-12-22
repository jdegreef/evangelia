<!-- The home page's landscape: a road winding over hills toward the dawn,
     drawn for Evangelia in the theme's own colours (the --art-* tokens), so it
     turns to lamplight with the page. The nearest hill is the page's ground,
     so the picture runs on into the page. Decorative. -->
<svg class="hero-art" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">
	<defs>
		<radialGradient id="hero-sun-glow" cx="0.5" cy="0.5" r="0.5">
			<stop offset="0" class="sun-glow" stop-opacity="0.75" />
			<stop offset="1" class="sun-glow" stop-opacity="0" />
		</radialGradient>
		<!-- Rays thin out to nothing rather than ending at an edge. -->
		<radialGradient id="hero-ray-fade" gradientUnits="userSpaceOnUse" cx="720" cy="230" r="190">
			<stop offset="0.3" class="ray" />
			<stop offset="1" class="ray" stop-opacity="0" />
		</radialGradient>
	</defs>
	<circle class="glow" cx="720" cy="230" r="230" fill="url(#hero-sun-glow)" />
	<g class="rays">
		{#each Array.from({ length: 13 }, (_, i) => -84 + i * 14) as angle (angle)}
			<path d="M720 230 L720 -40" transform="rotate({angle} 720 230)" />
		{/each}
	</g>
	<circle class="sun" cx="720" cy="230" r="44" />
	<path
		class="hill-far"
		d="M0 250C150 205 300 215 430 232S640 220 720 228 980 190 1120 215 1340 232 1440 214V420H0Z"
	/>
	<path class="cross" d="M1120 176v38M1110 188h20" />
	<path
		class="hill-mid"
		d="M0 300C170 262 330 290 470 280S650 255 760 268 1010 300 1160 276 1360 262 1440 280V420H0Z"
	/>
	<path class="hill-near" d="M0 352C210 318 420 346 600 334S900 316 1060 340 1330 360 1440 340V420H0Z" />
	<path class="road" d="M700 420C760 394 630 370 690 344S735 288 718 262h4C744 290 760 322 730 346S842 396 790 420Z" />
	<!-- Low in the sky, clear of the buttons above the picture. -->
	<g class="birds">
		<path d="M290 182q7-7 14 0q7-7 14 0" />
		<path d="M328 166q5-5 10 0q5-5 10 0" />
		<path d="M1216 176q6-6 12 0q6-6 12 0" />
	</g>
</svg>
