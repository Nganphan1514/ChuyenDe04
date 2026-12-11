import { useState } from "react";
import { Shield } from "lucide-react";
import { Navigate } from "react-router-dom";
import { SessionStatus } from "../components/ProtectedRoute";
import { homeForRole, useAuth } from "../context/AuthContext";

const inputStyle = "mt-2 min-h-11 w-full rounded-xl border border-line bg-[#111827] px-3 text-slate-100";

export default function LoginPage() {
  const { user, checking, error, signIn } = useAuth();
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  if (user && homeForRole(user.role) !== "/login") return <Navigate to={homeForRole(user.role)} replace />;
  if (checking || error) return <SessionStatus />;

  async function handleSubmit(event) {
    event.preventDefault();
    if (submitting) return;
    const form = new FormData(event.currentTarget);
    const username = form.get("username").trim();
    if (username.length < 2) {
      setMessage("Tên đăng nhập phải có ít nhất 2 ký tự.");
      return;
    }
    setMessage("");
    setSubmitting(true);
    try {
      await signIn({ username, password: form.get("password") });
    } catch (requestError) {
      if (requestError.response?.status === 401) {
        setMessage(requestError.response.data?.detail === "Account is deactivated"
          ? "Tài khoản đã bị vô hiệu hóa. Hãy liên hệ quản lý."
          : "Tên đăng nhập hoặc mật khẩu chưa đúng.");
      } else {
        setMessage("Không thể đăng nhập lúc này. Hãy kiểm tra kết nối rồi thử lại.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-[#0b1120] px-4 py-8 text-slate-100">
      <section className="w-full max-w-sm rounded-2xl border border-slate-700 bg-[#172033] p-6 shadow-xl sm:p-8">
        <div className="mb-6 flex items-center gap-3">
          <span className="brand-icon"><Shield size={21} aria-hidden="true" /></span>
          <h1 className="text-2xl font-bold">Đăng nhập SleepAlert</h1>
        </div>
        <form className="space-y-4" onSubmit={handleSubmit}>
          <label className="block text-sm" htmlFor="username">
            Tên đăng nhập
            <input className={inputStyle} id="username" name="username" autoComplete="username" required minLength={2} maxLength={64} />
          </label>
          <label className="block text-sm" htmlFor="password">
            Mật khẩu
            <input className={inputStyle} id="password" name="password" type="password" autoComplete="current-password" required minLength={4} maxLength={128} />
          </label>
          {(message || user) && <p className="text-sm text-red-300" role="alert">{message || "Tài khoản chưa được cấp quyền truy cập."}</p>}
          <button className="min-h-11 w-full rounded-xl bg-sky-400 px-4 font-semibold text-slate-950 hover:bg-sky-300 disabled:opacity-60" disabled={submitting}>
            {submitting ? "Đang đăng nhập…" : "Đăng nhập"}
          </button>
        </form>
      </section>
    </main>
  );
}
