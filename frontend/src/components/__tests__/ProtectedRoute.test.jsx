import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";
import ProtectedRoute from "../ProtectedRoute";

const mockUseAuth = vi.fn();

vi.mock("../../context/AuthContext", () => ({
  useAuth: () => mockUseAuth(),
  homeForRole: (role) => (role === "ADMIN" ? "/admin/dashboard" : role === "DRIVER" ? "/driver/home" : "/login"),
}));

afterEach(() => {
  cleanup();
  mockUseAuth.mockReset();
});

function renderRoutes(initialPath, role) {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <Routes>
        <Route path="/login" element={<div>LOGIN_PAGE</div>} />
        <Route path="/driver/home" element={<div>DRIVER_HOME</div>} />
        <Route path="/admin/dashboard" element={<div>ADMIN_DASHBOARD</div>} />
        <Route element={<ProtectedRoute role={role} />}>
          <Route path="/protected" element={<div>PROTECTED_CONTENT</div>} />
        </Route>
      </Routes>
    </MemoryRouter>
  );
}

describe("ProtectedRoute RBAC guard", () => {
  it("redirects unauthenticated users to /login", () => {
    mockUseAuth.mockReturnValue({ user: null, checking: false, error: false });
    renderRoutes("/protected", "ADMIN");
    expect(screen.getByText("LOGIN_PAGE")).toBeTruthy();
  });

  it("redirects DRIVER attempting ADMIN route to /driver/home", () => {
    mockUseAuth.mockReturnValue({ user: { role: "DRIVER" }, checking: false, error: false });
    renderRoutes("/protected", "ADMIN");
    expect(screen.getByText("DRIVER_HOME")).toBeTruthy();
  });

  it("renders protected route when role matches", () => {
    mockUseAuth.mockReturnValue({ user: { role: "ADMIN" }, checking: false, error: false });
    renderRoutes("/protected", "ADMIN");
    expect(screen.getByText("PROTECTED_CONTENT")).toBeTruthy();
  });
});
