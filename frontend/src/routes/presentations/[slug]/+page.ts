import { error } from "@sveltejs/kit";
import { getPresentation } from "$lib/learn";

export const load = async ({ fetch, params }) => {
  const presentation = await getPresentation(fetch, params.slug);
  if (!presentation) error(404);
  return { presentation, languages: presentation.languages };
};
