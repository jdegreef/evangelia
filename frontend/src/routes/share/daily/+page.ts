import { listQuestions, listTestimonies } from "$lib/api";
import type { DailyItem } from "$lib/dailyPost";

export const load = async ({ fetch }) => {
  const [questions, testimonies] = await Promise.all([
    listQuestions(fetch),
    listTestimonies(fetch),
  ]);
  return {
    questions: [...questions]
      .sort((a, b) => a.order - b.order)
      .map(
        (q): DailyItem => ({
          kind: "question",
          title: q.title,
          summary: q.summary,
          path: `/questions/${q.slug}/`,
        }),
      ),
    testimonies: testimonies.map(
      (s): DailyItem => ({
        kind: "testimony",
        title: s.title,
        summary: s.summary,
        path: `/testimonies/${s.slug}/`,
      }),
    ),
  };
};
