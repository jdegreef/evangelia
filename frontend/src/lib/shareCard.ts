/**
 * Draws a square share card (a verse, its reference, the resource's title and
 * the site) on a canvas, for sending on WhatsApp or anywhere an image goes.
 * Browser only.
 */
import { wrapLines } from './share';

const SIZE = 1080;
const PAD = 96;

export interface CardText {
	verse: string;
	reference: string;
	title: string;
	site: string;
}

function token(name: string, fallback: string): string {
	const value = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
	return value || fallback;
}

export async function drawCard(text: CardText): Promise<Blob> {
	await document.fonts?.ready;
	const canvas = document.createElement('canvas');
	canvas.width = canvas.height = SIZE;
	const ctx = canvas.getContext('2d');
	if (!ctx) throw new Error('No canvas');

	// The site's own colours where it defines them, else the family's oxblood.
	const accent = token('--color-accent', '#8a2f2a');
	const paper = '#faf6ef';
	const serif = token('--font-serif', 'Georgia, serif');
	const sans = token('--font-sans', 'system-ui, sans-serif');

	ctx.fillStyle = paper;
	ctx.fillRect(0, 0, SIZE, SIZE);
	ctx.fillStyle = accent;
	ctx.fillRect(0, 0, SIZE, 24);
	ctx.fillRect(0, SIZE - 24, SIZE, 24);

	// The verse, as large as fits between the header and the footer.
	const top = PAD + 40;
	const bottom = SIZE - PAD - 170;
	const width = SIZE - PAD * 2;
	let size = 68;
	let lines: string[] = [];
	for (; size >= 28; size -= 2) {
		ctx.font = `${size}px ${serif}`;
		lines = wrapLines(`“${text.verse}”`, width, (s) => ctx.measureText(s).width);
		if (lines.length * size * 1.35 <= bottom - top) break;
	}
	ctx.fillStyle = '#221c15';
	ctx.textBaseline = 'top';
	const blockHeight = lines.length * size * 1.35;
	let y = top + (bottom - top - blockHeight) / 2;
	for (const line of lines) {
		ctx.fillText(line, PAD, y);
		y += size * 1.35;
	}

	ctx.fillStyle = accent;
	ctx.font = `600 40px ${sans}`;
	ctx.fillText(text.reference, PAD, bottom + 24);

	ctx.fillStyle = '#6e6358';
	ctx.font = `32px ${sans}`;
	const [title] = wrapLines(text.title, width, (s) => ctx.measureText(s).width);
	ctx.fillText(title ?? '', PAD, SIZE - PAD - 72);
	ctx.font = `600 32px ${sans}`;
	ctx.fillText(text.site, PAD, SIZE - PAD - 24);

	return new Promise((resolve, reject) =>
		canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('No image'))), 'image/png')
	);
}
