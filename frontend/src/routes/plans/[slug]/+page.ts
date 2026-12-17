import { error } from "@sveltejs/kit";
import { getPassages } from "$lib/api";
import { getPlan } from "$lib/learn";

/** Plans longer than this load their text on demand instead of prerendering it. */
const LONG_PLAN_DAYS = 60;

export const load = async ({ fetch, params }) => {
  const plan = await getPlan(fetch, params.slug);
  if (!plan) error(404);
  // Every day's text, prerendered into the page so a day can be read offline.
  // A long plan (the Bible in a year) would make a page of several megabytes,
  // so its text loads a day at a time when the reader opens it.
  const passages =
    plan.days.length > LONG_PLAN_DAYS
      ? []
      : await getPassages(fetch, [...new Set(plan.days.flatMap((d) => d.passages))]);
  return { plan, passages, languages: plan.languages };
};
