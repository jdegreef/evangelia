import { listPlans } from "$lib/learn";

export const load = async ({ fetch }) => ({ plans: await listPlans(fetch) });
