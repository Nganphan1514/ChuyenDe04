import { useState } from "react";
import { useAuth } from "../context/AuthContext";

export default function LogoutButton() {
  const { signOut } = useAuth();
  const [pending, setPending] = useState(false);

  async function handleClick() {
    setPending(true);
    try {
      await signOut();
    } catch {
      // The local session was cleared even if the backend was unavailable.
    }
  }

  return (
    <button className="portal-switch min-h-11" onClick={handleClick} disabled={pending}>
      {pending ? "Đang đăng xuất…" : "Đăng xuất"}
    </button>
  );
}
