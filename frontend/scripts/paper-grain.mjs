// Draws the paper grain tiles (static/paper-grain-light.png and -dark.png)
// once, so the browser paints a small picture instead of running an SVG
// noise filter on every page. Run by hand if the grain should change:
//   node scripts/paper-grain.mjs
import { writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Resvg } from '@resvg/resvg-js';

const stat = join(dirname(fileURLToPath(import.meta.url)), '..', 'static');
// Each tone's fibre colour (r g b, 0 to 1) and strength.
const tones = { light: ['.35', '.27', '.16', '.09'], dark: ['1', '.9', '.75', '.05'] };
for (const [name, [r, g, b, a]] of Object.entries(tones)) {
	const svg =
		`<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120"><filter id="n">` +
		`<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" stitchTiles="stitch"/>` +
		`<feColorMatrix values="0 0 0 0 ${r} 0 0 0 0 ${g} 0 0 0 0 ${b} 0 0 0 ${a} 0"/></filter>` +
		`<rect width="120" height="120" filter="url(#n)"/></svg>`;
	const png = new Resvg(svg).render().asPng();
	await writeFile(join(stat, `paper-grain-${name}.png`), png);
	console.log(`static/paper-grain-${name}.png`, png.length, 'bytes');
}
