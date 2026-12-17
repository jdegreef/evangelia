import { describe, expect, it } from "vitest";
import { formatDate } from "./dates";

describe("formatDate", () => {
  it("formats in the reader language without shifting the day", () => {
    expect(formatDate("2026-12-15", "en")).toBe("Dec 15");
    expect(formatDate("2026-12-15", "es")).toMatch(/^15 dic/);
  });
  it("is empty for junk", () => {
    expect(formatDate("nope", "en")).toBe("");
  });
});
