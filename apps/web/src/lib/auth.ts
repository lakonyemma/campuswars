const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const ACCESS_KEY = "campuswars_access";
const REFRESH_KEY = "campuswars_refresh";

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(ACCESS_KEY);
}

export function saveTokens(access: string, refresh: string): void {
  window.localStorage.setItem(ACCESS_KEY, access);
  window.localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens(): void {
  window.localStorage.removeItem(ACCESS_KEY);
  window.localStorage.removeItem(REFRESH_KEY);
}

export async function authenticatedFetch(path: string, init: RequestInit = {}): Promise<Response> {
  let access = getAccessToken();
  if (!access) return new Response(JSON.stringify({ detail: "Sign in to continue." }), { status: 401 });

  const send = (token: string) => fetch(`${API_URL}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init.headers, Authorization: `Bearer ${token}` },
  });

  const response = await send(access);
  if (response.status !== 401) return response;

  const refresh = window.localStorage.getItem(REFRESH_KEY);
  if (!refresh) {
    clearTokens();
    return response;
  }

  const refreshed = await fetch(`${API_URL}/api/auth/token/refresh/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh }),
  });
  if (!refreshed.ok) {
    clearTokens();
    return response;
  }

  const tokens = await refreshed.json() as { access: string };
  access = tokens.access;
  window.localStorage.setItem(ACCESS_KEY, access);
  return send(access);
}
