// Front-end/src/utils/__tests__/routeHelpers.spec.js
import { describe, it, expect } from "vitest";
import { getPathForRole } from "../routeHelpers";

describe("getPathForRole", () => {
  it("returns home when no token", () => {
    expect(getPathForRole("student", null)).toBe("/");
  });

  it("maps roles to default paths when authenticated", () => {
    expect(getPathForRole("student", "t")).toBe("/student");
    expect(getPathForRole("supervisor", "t")).toBe("/supervisor");
    expect(getPathForRole("convenor", "t")).toBe("/convenor");
  });
});