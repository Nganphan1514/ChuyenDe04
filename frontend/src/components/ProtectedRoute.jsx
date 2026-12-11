import { Navigate, Outlet } from "react-router-dom";
import { homeForRole, useAuth } from "../context/AuthContext";

export function SessionStatus() {
  const { checking, retrySession } = useAuth();
  return (
    <main className="grid min-h-screen place-items-center px-4 text-center">
      {checking ? <p role="status">Đang kiểm tra phiên đăng nhập…</p> : (
        <div>
          <p role="alert">Không thể xác minh phiên đăng nhập. Hãy kiểm tra kết nối.</p>
          <button className="portal-switch mx-auto mt-3" onClick={retrySession}>Thử lại</button>
        </div>
      )}
    </main>
  );
}

export default function ProtectedRoute({ role }) {
  const { user, checking, error } = useAuth();
  if (checking || error) return <SessionStatus />;
  if (!user) return <Navigate to="/login" replace />;
  if (role !== user.role) return <Navigate to={homeForRole(user.role)} replace />;
  return <Outlet />;
}
