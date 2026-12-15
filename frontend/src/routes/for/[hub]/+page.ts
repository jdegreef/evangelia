import { error } from '@sveltejs/kit';
import { listQuestions, listTestimonies } from '$lib/api';
import { hubByKey, HUBS, pick } from '$lib/hubs';
import { listCourses, listPlans } from '$lib/learn';
import { listResources } from '$lib/share';

export const entries = () => HUBS.map((h) => ({ hub: h.key }));

export const load = async ({ fetch, params }) => {
	const hub = hubByKey(params.hub);
	if (!hub) error(404);
	const [questions, resources, courses, plans, testimonies] = await Promise.all([
		listQuestions(fetch),
		listResources(fetch),
		listCourses(fetch),
		listPlans(fetch),
		hub.background ? listTestimonies(fetch, { background: hub.background }) : Promise.resolve([])
	]);
	return {
		hub,
		questions: pick(hub.questions, questions),
		resources: pick(hub.resources, resources),
		courses: pick(hub.courses, courses),
		plans: pick(hub.plans, plans),
		testimonies: testimonies.slice(0, 4)
	};
};
