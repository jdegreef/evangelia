// Draws the app and home-screen icons in static/ from the brand mark
// (static/favicon.svg). Run by hand after changing the mark:
//   node scripts/app-icons.mjs
import { readFile, writeFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Resvg } from '@resvg/resvg-js';

const stat = join(dirname(fileURLToPath(import.meta.url)), '..', 'static');
const mark = await readFile(join(stat, 'favicon.svg'), 'utf8');
const fill = mark.match(/<rect[^>]*fill="(#[0-9a-fA-F]+)"/)[1];
const inner = mark.replace(/^<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '').replace(/<rect[^>]*\/>/, '');

// Full-bleed square: phones round or mask it themselves. `scale` keeps the
// book inside the maskable safe zone.
const square = (scale) =>
	`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="${fill}"/>` +
	`<g transform="translate(${32 - 32 * scale} ${32 - 32 * scale}) scale(${scale})">${inner}</g></svg>`;

const icons = [
	['apple-touch-icon.png', square(0.92), 180],
	['icon-192.png', mark, 192],
	['icon-512.png', mark, 512],
	['icon-maskable-512.png', square(0.72), 512],
	['favicon-32.png', mark, 32]
];
for (const [name, svg, size] of icons) {
	const png = new Resvg(svg, { fitTo: { mode: 'width', value: size } }).render().asPng();
	await writeFile(join(stat, name), png);
	console.log(`static/${name}`);
}
