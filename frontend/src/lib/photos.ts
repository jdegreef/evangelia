/**
 * Licensed photographs the site shows, each with its credit. Empty slots fall
 * back to the drawn art, so the site never waits on a photo. To add one: put
 * the file in static/photos/ (about 1600px wide, WebP or JPEG, under 250 KB),
 * fill its slot below, and check the licence allows use without permission
 * (Unsplash, Pexels, CC0 or CC BY with this credit). docs/photos.md is the
 * editors' guide; never use a photo that could be taken for a testimony's
 * real subject.
 */
export interface Photo {
	/** Path under static/, e.g. '/photos/hero-dawn.webp'. */
	src: string;
	width: number;
	height: number;
	/** What the picture shows, for screen readers; '' when purely decorative. */
	alt: string;
	/** As the licence asks, e.g. 'Ana Pérez / Unsplash'. */
	credit: string;
	/** The photo's page at its source. */
	creditUrl: string;
	licence: 'Unsplash' | 'Pexels' | 'CC0' | 'CC BY 4.0' | 'Own';
}

export type PhotoSlot = 'hero';

export const PHOTOS: Record<PhotoSlot, Photo | null> = {
	// The home page's hero: light over open country, a road, or a dawn sky.
	hero: null
};
