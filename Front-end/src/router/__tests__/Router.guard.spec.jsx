// Front-end/src/router/__tests__/Router.guard.spec.jsx
import { describe, it, expect } from "vitest";
import { MemoryRouter } from "react-router";
import { render, screen } from "@testing-library/react";
import { Router } from "../Router";

// mock 
vi.mock("../../pages/Home", () => ({ default: () => <div data-testid="home">Home</div> }));
vi.mock("../../pages/Create", () => ({ default: () => <div data-testid="create">Create</div> }));
vi.mock("../../pages/Student", () => ({ default: () => <div data-testid="student">Student</div> }));
vi.mock("../../pages/Supervisor", () => ({ default: () => <div data-testid="supervisor">Supervisor</div> }));
vi.mock("../../pages/Convenor", () => ({ default: () => <div data-testid="convenor">Convenor</div> }));

// mock useAuth
vi.mock("../../contexts/AuthContext", () => {
  return {
    // Router.jsx  hook 
    useAuth: () => ({ token: null, role: null }),
  };
});

describe("Router guard", () => {
  it("unauthenticated users see Home", () => {
    render(
      <MemoryRouter initialEntries={["/create"]}>
        <Router />
      </MemoryRouter>
    );
    expect(screen.getByTestId("home")).toBeTruthy();
  });

  it("student can access /create", async () => {
    // mock：student
    vi.doMock("../../contexts/AuthContext", () => ({
      useAuth: () => ({ token: "t", role: "student" }),
    }));
    const { Router: R2 } = await import("../Router");

    render(
      <MemoryRouter initialEntries={["/create"]}>
        <R2 />
      </MemoryRouter>
    );
    expect(screen.getByTestId("create")).toBeTruthy();
  });

  it("supervisor visiting /create is redirected to /supervisor", async () => {
    vi.doMock("../../contexts/AuthContext", () => ({
      useAuth: () => ({ token: "t", role: "supervisor" }),
    }));
    const { Router: R2 } = await import("../Router");

    render(
      <MemoryRouter initialEntries={["/create"]}>
        <R2 />
      </MemoryRouter>
    );
    expect(screen.getByTestId("supervisor")).toBeTruthy();
  });
});