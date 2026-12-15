import { describe, expect, it } from "vitest";
import {
  addDays,
  dayNumber,
  pick,
  postText,
  type DailyItem,
} from "./dailyPost";

const q = (n: number): DailyItem => ({
  kind: "question",
  title: `Q${n}`,
  summary: `S${n}`,
  path: `/questions/q${n}/`,
});
const t = (n: number): DailyItem => ({
  kind: "testimony",
  title: `T${n}`,
  summary: "",
  path: `/testimonies/t${n}/`,
});
const questions = [q(1), q(2), q(3), q(4), q(5), q(6), q(7), q(8)];

describe("pick", () => {
  it("gives a testimony on Sunday and questions in order through the week", () => {
    expect(dayNumber("2026-12-13")).toBe(343); // a Sunday
    expect(pick("2026-12-13", questions, [t(1), t(2)])?.kind).toBe("testimony");
    const week = [14, 15, 16, 17, 18, 19].map(
      (d) => pick(`2026-12-${d}`, questions, [t(1)])!.title,
    );
    expect(new Set(week).size).toBe(6);
    expect(pick("2026-12-20", questions, [t(1)])?.kind).toBe("testimony");
  });
  it("uses questions every day when there are no testimonies, and is stable", () => {
    expect(pick("2026-12-13", questions, [])?.kind).toBe("question");
    expect(pick("2026-12-15", questions, [])).toEqual(
      pick("2026-12-15", questions, []),
    );
    expect(pick("2026-12-15", questions, [])).not.toEqual(
      pick("2026-12-16", questions, []),
    );
  });
  it("is null with nothing to post", () => {
    expect(pick("2026-12-15", [], [])).toBeNull();
  });
});

describe("postText", () => {
  it("bolds the title and ends with the link", () => {
    expect(
      postText(
        q(1),
        "https://evangelia.life/questions/q1/",
        "Question of the day",
        "Read more:",
      ),
    ).toBe(
      "Question of the day\n\n*Q1*\n\nS1\n\nRead more: https://evangelia.life/questions/q1/",
    );
    expect(postText(t(1), "u", "L", "M")).toBe("L\n\n*T1*\n\nM u");
  });
});

describe("addDays", () => {
  it("crosses month and year ends", () => {
    expect(addDays("2026-12-31", 1)).toBe("2027-01-01");
    expect(addDays("2026-03-01", -1)).toBe("2026-02-28");
  });
});
