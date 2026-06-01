const AUTH_KEY = "career-copilot-auth";

export function readAccessToken(): string | null {
  const raw = localStorage.getItem(AUTH_KEY);
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw);
    return parsed?.state?.accessToken ?? null;
  } catch {
    return null;
  }
}

export function clearAuthToken() {
  localStorage.removeItem(AUTH_KEY);
}
