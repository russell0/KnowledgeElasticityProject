import { describe, expect, it } from "vitest";
import { fmtCI, fmtNumber, fmtMonth } from "@/lib/utils/format";

describe("format helpers", () => {
  it("formats numbers with default precision", () => {
    expect(fmtNumber(0.832)).toBe("0.83");
    expect(fmtNumber(1.205, 2)).toBe("1.21");
  });
  it("formats CI tuples", () => {
    expect(fmtCI(0.61, 1.05)).toBe("[0.61, 1.05]");
    expect(fmtCI(null, null)).toBe("");
  });
  it("formats months", () => {
    expect(fmtMonth("2024-06-01")).toMatch(/Jun/);
  });
});
