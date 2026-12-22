import { error } from "@sveltejs/kit";
import { getPassages } from "$lib/api";
import { getLesson } from "$lib/learn";
import { glossaryTerms } from "$lib/glossaryLinks";

export const load = async ({ fetch, params }) => {
  const lesson = await getLesson(fetch, params.slug, params.lesson);
  if (!lesson) error(404);
  return {
    lesson,
    passages: await getPassages(fetch, lesson.passages),
    terms: await glossaryTerms(fetch),
    languages: lesson.languages,
  };
};
