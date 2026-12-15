import { getPassages } from "$lib/api";
import { CARD_REFS } from "$lib/verseCards";

export const load = async ({ fetch }) => ({
  passages: await getPassages(fetch, [...CARD_REFS]),
});
