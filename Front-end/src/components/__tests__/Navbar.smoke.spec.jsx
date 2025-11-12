// Front-end/src/components/__tests__/Navbar.smoke.spec.jsx
import { describe, it, expect } from "vitest";
import { MemoryRouter } from "react-router";
import { render } from "@testing-library/react";
import { Navbar } from "../Navbar";

vi.mock("../../contexts/AuthContext", () => ({
  useAuth: () => ({ token: null, role: null }),
}));

describe("Navbar (smoke)", () => {
  it("renders without crashing", () => {
    const { container } = render(
      <MemoryRouter>
        <Navbar />
      </MemoryRouter>
    );
    expect(container).toBeTruthy();
  });
});