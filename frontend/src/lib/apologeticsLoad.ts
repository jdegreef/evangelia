import { error } from '@sveltejs/kit';
import { getPassages, getStudy, listStudies } from './api';
import type { StudySection } from './types';

type Fetch = typeof globalThis.fetch;

export const studyListLoader =
	(section: StudySection) =>
	async ({ fetch }: { fetch: Fetch }) => ({ section, studies: await listStudies(fetch, section) });

export const studyLoader =
	(section: StudySection) =>
	async ({ fetch, params }: { fetch: Fetch; params: { slug: string } }) => {
		const study = await getStudy(fetch, params.slug);
		if (!study || study.section !== section) error(404);
		return { study, passages: await getPassages(fetch, study.passages), languages: study.languages };
	};
