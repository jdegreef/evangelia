import { error } from "@sveltejs/kit";
import { getPassages } from "$lib/api";
import { getCourse } from "$lib/learn";

export const load = async ({ fetch, params }) => {
  const course = await getCourse(fetch, params.slug);
  if (!course) error(404);
  return {
    course,
    passages: await getPassages(fetch, course.passages),
    languages: course.languages,
  };
};
