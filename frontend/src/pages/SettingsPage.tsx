import { useMutation, useQuery } from "@tanstack/react-query";
import { api } from "../services/api";
import { useAuthStore } from "../stores/authStore";

export function SettingsPage() {
  const user = useAuthStore((state) => state.user);
  const { data = {} } = useQuery({ queryKey: ["settings"], queryFn: () => api<Record<string, unknown>>("/settings") });
  const mutation = useMutation({ mutationFn: () => api("/settings", { method: "PUT", body: JSON.stringify({ theme: "system", ai_provider: "gemini" }) }) });
  return (
    <section className="grid gap-5 lg:grid-cols-2">
      <div className="panel">
        <h1 className="text-3xl font-semibold">Settings</h1>
        <p className="mt-3 text-sm text-slate-500">{user?.full_name} · {user?.email}</p>
        <p className="mt-1 text-sm text-slate-500">Organization: {user?.organization_id}</p>
      </div>
      <div className="panel">
        <h2 className="font-semibold">Automation policy</h2>
        <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">Approval-gated browser actions are enabled. External sending is disabled.</p>
        <button className="btn-primary mt-4" onClick={() => mutation.mutate()}>Save defaults</button>
        <pre className="mt-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-white">{JSON.stringify(data, null, 2)}</pre>
      </div>
    </section>
  );
}

