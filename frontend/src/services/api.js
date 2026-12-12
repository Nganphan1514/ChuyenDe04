import axios from "axios";

export const API_BASE = (import.meta.env.VITE_API_BASE_URL || "/api/v1").replace(/\/+$/, "");
const storageKey = "sleepalert.session";
const options = { baseURL: API_BASE, timeout: 10000 };
const publicApi = axios.create(options);
export const api = axios.create(options);

function readSession() {
  try {
    const tokens = JSON.parse(localStorage.getItem(storageKey));
    if (tokens?.access_token && tokens?.refresh_token) {
      return { ...tokens, id: Symbol() };
    }
  } catch {
    // Keep login usable when storage is unavailable or contains invalid JSON.
  }
  return null;
}

let session = readSession();
let pendingRefresh;
const listeners = new Set();

export const getSession = () => session;

export function subscribeToSession(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

function saveSession(tokens, id = Symbol()) {
  session = tokens && { access_token: tokens.access_token, refresh_token: tokens.refresh_token, id };
  try {
    if (session) localStorage.setItem(storageKey, JSON.stringify(session));
    else localStorage.removeItem(storageKey);
  } catch {
    // This session can still be used until the page reloads.
  }
  listeners.forEach((listener) => listener());
}

function refreshAccessToken(current) {
  if (pendingRefresh?.session === current) return pendingRefresh.promise;

  // Concurrent 401s share one refresh. A late response cannot revive a replaced session.
  const refresh = { session: current };
  refresh.promise = publicApi.post("/auth/refresh", { refresh_token: current.refresh_token })
    .then(({ data }) => {
      if (session === current) saveSession(data, current.id);
    })
    .catch((error) => {
      if (session === current && [401, 403].includes(error.response?.status)) saveSession(null);
      throw error;
    })
    .finally(() => {
      if (pendingRefresh === refresh) pendingRefresh = undefined;
    });
  pendingRefresh = refresh;
  return refresh.promise;
}

api.interceptors.request.use((config) => {
  if (config.sessionId && config.sessionId !== session?.id) throw new axios.CanceledError();
  config.sessionId = session?.id;
  config.accessToken = session?.access_token;
  if (session) config.headers.set("Authorization", `Bearer ${session.access_token}`);
  return config;
});

api.interceptors.response.use(undefined, async (error) => {
  const request = error.config;
  const current = session;
  if (error.response?.status !== 401 || !current || request?.sessionId !== current.id) throw error;
  if (request.retried) {
    if (request.accessToken === current.access_token) saveSession(null);
    throw error;
  }
  request.retried = true;
  if (request.accessToken === current.access_token) await refreshAccessToken(current);
  return api.request(request);
});

export async function login(credentials) {
  const { data } = await publicApi.post("/auth/login", credentials);
  saveSession(data);
  return data.user;
}

export async function changePassword(payload) {
  const id = session?.id;
  const { data } = await api.post("/auth/change-password", payload, { sessionId: id });
  if (session?.id === id) saveSession(data, id);
  return data.user;
}

export async function logout() {
  const id = session?.id;
  if (!id) return;
  try {
    await api.post("/auth/logout", null, { sessionId: id });
  } finally {
    if (session?.id === id) saveSession(null);
  }
}
