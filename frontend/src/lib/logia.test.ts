import { describe, expect, it } from "vitest";
import { logiaUrl } from "./logia";

describe("logiaUrl", () => {
  it("links covered chapters in English, with the verse anchor", () => {
    expect(logiaUrl("JHN.3.16", "en")).toBe("https://logia.faith/jhn/3/#v16");
    expect(logiaUrl("ROM.10.9-10", "en")).toBe(
      "https://logia.faith/rom/10/#v9",
    );
    expect(logiaUrl("1JN.5", "en")).toBe("https://logia.faith/1jn/5/");
  });
  it("is null for other languages, uncovered chapters and junk", () => {
    expect(logiaUrl("JHN.3.16", "es")).toBeNull();
    expect(logiaUrl("EPH.2.8", "en")).toBeNull();
    expect(logiaUrl("JOB.40.1", "en")).toBeNull();
    expect(logiaUrl("nope", "en")).toBeNull();
  });
});
