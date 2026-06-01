import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";

export function LoginPage() {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();
  const login = useAuthStore((state) => state.login);
  const register = useAuthStore((state) => state.register);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    const data = new FormData(event.currentTarget);
    try {
      if (mode === "login") {
        await login(String(data.get("email")), String(data.get("password")));
      } else {
        await register({
          email: String(data.get("email")),
          password: String(data.get("password")),
          full_name: String(data.get("full_name")),
          organization_name: String(data.get("organization_name"))
        });
      }
      navigate("/app");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    }
  }

  return (
    <main className="grid min-h-screen place-items-center bg-cloud px-4 dark:bg-slate-950">
      <form onSubmit={submit} className="glass w-full max-w-md rounded-xl p-6">
        <h1 className="text-2xl font-semibold text-slate-950 dark:text-white">
          {mode === "login" ? "Welcome back" : "Create workspace"}
        </h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Secure access to your career command center.</p>
        <div className="mt-6 space-y-3">
          {mode === "register" && <input className="field" name="full_name" placeholder="Full name" required />}
          {mode === "register" && <input className="field" name="organization_name" placeholder="Organization name" required />}
          <input className="field" name="email" placeholder="Email" type="email" required />
          <input className="field" name="password" placeholder="Password" type="password" required minLength={8} />
        </div>
        {error && <p className="mt-3 text-sm text-coral">{error}</p>}
        <button className="btn-primary mt-5 w-full" type="submit">
          {mode === "login" ? "Log in" : "Register"}
        </button>
        <button
          type="button"
          className="mt-4 w-full text-sm text-slate-500 dark:text-slate-400"
          onClick={() => setMode(mode === "login" ? "register" : "login")}
        >
          {mode === "login" ? "Need an account?" : "Already have an account?"}
        </button>
      </form>
    </main>
  );
}

