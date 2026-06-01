import { useQuery } from "@tanstack/react-query";
import { EmptyState } from "../components/ui/EmptyState";
import { api } from "../services/api";
import type { OutreachDraft } from "../types/api";

export function OutreachPage() {
  const { data = [] } = useQuery({ queryKey: ["outreach"], queryFn: () => api<OutreachDraft[]>("/outreach") });
  return (
    <section>
      <h1 className="text-3xl font-semibold">Outreach center</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">Review generated emails, connection notes, and follow-ups before anything leaves the platform.</p>
      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        {data.length === 0 ? (
          <EmptyState title="No drafts yet">Generate a draft from a job detail page.</EmptyState>
        ) : (
          data.map((draft) => (
            <article key={draft.id} className="panel">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium uppercase tracking-wide text-brand-500">{draft.channel}</span>
                <span className="rounded-full bg-slate-100 px-2 py-1 text-xs dark:bg-white/10">{draft.status}</span>
              </div>
              {draft.subject && <h2 className="mt-3 font-semibold">{draft.subject}</h2>}
              <p className="mt-3 whitespace-pre-wrap text-sm leading-6 text-slate-600 dark:text-slate-300">{draft.body}</p>
              <button className="btn-primary mt-4">Approve draft</button>
            </article>
          ))
        )}
      </div>
    </section>
  );
}

