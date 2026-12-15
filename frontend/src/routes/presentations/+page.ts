import { listPresentations } from "$lib/learn";

export const load = async ({ fetch }) => ({
  presentations: await listPresentations(fetch),
});
