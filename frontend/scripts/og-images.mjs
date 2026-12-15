// Draws a social card (1200x630 PNG) for every prerendered page, after
// `vite build`. Seo.svelte points each page's og:image at
// /og/<path>/card.png; this writes those files into build/og/ from the page's
// own og:title and og:description, in the site's faces and colours (read
// from src/app.css, so a token change reaches the cards too). docs/seo.md.
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Resvg } from '@resvg/resvg-js';
import satori from 'satori';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const build = join(root, 'build');
const font = (pkg, file) => readFile(join(root, 'node_modules', pkg, 'files', file));

/** The light theme's tokens from app.css's first :root block. */
async function tokens() {
	const css = await readFile(join(root, 'src/app.css'), 'utf8');
	const block = css.slice(css.indexOf(':root {'), css.indexOf('}', css.indexOf(':root {')));
	const get = (name) => block.match(new RegExp(`--${name}:\\s*(#[0-9a-fA-F]{3,8})`))?.[1];
	const t = { bg: get('bg'), surface2: get('surface-2'), text: get('text'), muted: get('muted'), accent: get('accent'), gold: get('gold'), line: get('line') };
	for (const [k, v] of Object.entries(t)) if (!v) throw new Error(`og-images: token ${k} not found in app.css`);
	return t;
}

async function* pages(dir) {
	for (const entry of await readdir(dir, { withFileTypes: true })) {
		const path = join(dir, entry.name);
		if (entry.isDirectory() && entry.name !== '_app' && entry.name !== 'og') yield* pages(path);
		else if (entry.name === 'index.html') yield path;
	}
}

const decode = (s) =>
	s
		.replace(/&quot;/g, '"')
		.replace(/&#39;|&#x27;/g, "'")
		.replace(/&lt;/g, '<')
		.replace(/&gt;/g, '>')
		.replace(/&amp;/g, '&');
const meta = (html, prop) => {
	const found = html.match(new RegExp(`<meta[^>]+property="${prop}"[^>]+content="([^"]*)"`));
	return found ? decode(found[1]) : '';
};
const clip = (s, n) => (s.length > n ? s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…' : s);

// The home page's landscape, as a band along the card's foot.
const hills = (t) =>
	'data:image/svg+xml;base64,' +
	Buffer.from(
		`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="150" viewBox="0 0 1200 150">` +
			`<circle cx="1040" cy="70" r="40" fill="${t.gold}" fill-opacity="0.35"/>` +
			`<path d="M0 70C140 40 260 52 380 62S560 50 660 58 860 30 980 48 1140 62 1200 50V150H0Z" fill="${t.accent}" fill-opacity="0.16"/>` +
			`<path d="M0 104C150 80 290 100 420 94S640 74 760 86 980 106 1100 92 1180 86 1200 90V150H0Z" fill="${t.accent}" fill-opacity="0.32"/>` +
			`<path d="M0 132C180 112 380 128 560 122S860 112 1000 126 1150 134 1200 128V150H0Z" fill="${t.surface2}"/>` +
			`</svg>`
	).toString('base64');

function card(t, { site, title, description, url }) {
	const h = (type, style, children) => ({ type, props: { style, children } });
	const size = title.length > 60 ? 56 : 68;
	return h('div', { width: 1200, height: 630, display: 'flex', flexDirection: 'column', background: t.bg, position: 'relative' }, [
		h('div', { position: 'absolute', top: 0, left: 0, width: 1200, height: 6, display: 'flex', backgroundImage: `linear-gradient(90deg, ${t.accent} 0%, ${t.accent} 55%, ${t.gold} 100%)` }, []),
		{ type: 'img', props: { src: hills(t), width: 1200, height: 150, style: { position: 'absolute', left: 0, bottom: 0 } } },
		h('div', { display: 'flex', flexDirection: 'column', padding: '72px 84px 0', width: 1040 }, [
			h('div', { display: 'flex', fontFamily: 'Hanken', fontWeight: 700, fontSize: 22, letterSpacing: 4, textTransform: 'uppercase', color: t.accent, marginBottom: 26 }, site),
			h('div', { display: 'flex', fontFamily: 'Fraunces', fontWeight: 600, fontSize: size, lineHeight: 1.08, letterSpacing: -1, color: t.text }, clip(title, 110)),
			description
				? h('div', { display: 'flex', fontFamily: 'Gentium', fontSize: 30, lineHeight: 1.4, color: t.muted, marginTop: 26 }, clip(description, 150))
				: h('div', { display: 'flex' }, [])
		]),
		h('div', { position: 'absolute', right: 84, top: 72, display: 'flex', fontFamily: 'Hanken', fontWeight: 500, fontSize: 22, color: t.muted }, url)
	]);
}

const t = await tokens();
const fonts = [
	{ name: 'Fraunces', weight: 600, style: 'normal', data: await font('@fontsource/fraunces', 'fraunces-latin-600-normal.woff') },
	{ name: 'Hanken', weight: 500, style: 'normal', data: await font('@fontsource/hanken-grotesk', 'hanken-grotesk-latin-500-normal.woff') },
	{ name: 'Hanken', weight: 700, style: 'normal', data: await font('@fontsource/hanken-grotesk', 'hanken-grotesk-latin-700-normal.woff') },
	{ name: 'Gentium', weight: 400, style: 'normal', data: await font('@fontsource/gentium-book-plus', 'gentium-book-plus-latin-400-normal.woff') }
];

let made = 0;
for await (const file of pages(build)) {
	const html = await readFile(file, 'utf8');
	const image = meta(html, 'og:image');
	const at = image.indexOf('/og/');
	if (at < 0 || !image.endsWith('/card.png')) continue; // a page with its own picture
	const pagePath = '/' + relative(build, dirname(file)).split('\\').join('/');
	const expected = `/og${pagePath === '/' ? '' : pagePath}/card.png`;
	if (image.slice(at) !== expected) throw new Error(`og-images: ${file} points at ${image}, expected ${expected}`);
	const site = meta(html, 'og:site_name') || 'Evangelia';
	const host = new URL(image).host;
	const svg = await satori(
		card(t, { site, title: meta(html, 'og:title') || site, description: meta(html, 'og:description'), url: host }),
		{ width: 1200, height: 630, fonts }
	);
	const png = new Resvg(svg, { fitTo: { mode: 'width', value: 1200 } }).render().asPng();
	const out = join(build, expected);
	await mkdir(dirname(out), { recursive: true });
	await writeFile(out, png);
	made++;
}
console.log(`og-images: ${made} social cards written to build/og/`);
