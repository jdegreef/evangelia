import { listTestimonies } from '$lib/api';

export const load = async ({ fetch }) => ({ testimonies: await listTestimonies(fetch) });
