import { listCourses } from "$lib/learn";

export const load = async ({ fetch }) => ({
  courses: await listCourses(fetch),
});
