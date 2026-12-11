import { createContext, useContext, useEffect, useState, useSyncExternalStore } from "react";
import { api, getSession, login, logout, subscribeToSession } from "../services/api";

const AuthContext = createContext(null);

export function homeForRole(role) {
  if (role === "ADMIN") return "/admin/dashboard";
  if (role === "DRIVER") return "/driver/home";
  return "/login";
}

export function AuthProvider({ children }) {
  const session = useSyncExternalStore(subscribeToSession, getSession);
  const sessionId = session?.id;
  const [verified, setVerified] = useState(null);
  const [failedSessionId, setFailedSessionId] = useState(null);
  const [attempt, setAttempt] = useState(0);
  const user = verified?.id === sessionId && sessionId ? verified.user : null;

  useEffect(() => {
    if (!sessionId || user) return undefined;
    let active = true;
    api.get("/auth/me", { sessionId })
      .then(({ data }) => {
        if (active) setVerified({ id: sessionId, user: data });
      })
      .catch(() => {
        if (active) setFailedSessionId(sessionId);
      });
    return () => { active = false; };
  }, [sessionId, user, attempt]);

  async function signIn(credentials) {
    const account = await login(credentials);
    setVerified({ id: getSession()?.id, user: account });
  }

  function retrySession() {
    setFailedSessionId(null);
    setAttempt((previous) => previous + 1);
  }

  const error = Boolean(sessionId && !user && failedSessionId === sessionId);
  const value = {
    user,
    accessToken: session?.access_token,
    checking: Boolean(sessionId && !user && !error),
    error,
    retrySession,
    signIn,
    signOut: logout,
  };
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  return useContext(AuthContext);
}
