import { error } from "@sveltejs/kit";
import { getPassages } from "$lib/api";
import { getPlan } from "$lib/learn";

export const load = async ({ fetch, params }) => {
  const plan = await getPlan(fetch, params.slug);
  if (!plan) error(404);
  // Every day's text, prerendered into the page so a day can be read offline.
  const passages = await getPassages(fetch, [
    ...new Set(plan.days.flatMap((d) => d.passages)),
  ]);
  return { plan, passages, languages: plan.languages };
};
