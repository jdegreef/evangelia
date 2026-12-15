import { describe, expect, it } from "vitest";
import { CARD_REFS, sheets } from "./verseCards";

describe("sheets", () => {
  it("puts eight cards on a sheet", () => {
    expect(sheets([...CARD_REFS]).map((s) => s.length)).toEqual([8, 4]);
    expect(sheets([])).toEqual([]);
  });
  it("has no duplicate verses", () => {
    expect(new Set(CARD_REFS).size).toBe(CARD_REFS.length);
  });
});
