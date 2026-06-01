import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, XCircle } from "lucide-react";
import { EmptyState } from "../components/ui/EmptyState";
import { api } from "../services/api";
import type { ApprovalItem } from "../types/api";

export function ApprovalCenterPage() {
  const queryClient = useQueryClient();
  const { data = [] } = useQuery({
    queryKey: ["approvals"],
    queryFn: () => api<ApprovalItem[]>("/automation/approvals")
  });
  const decide = useMutation({
    mutationFn: ({ id, decision }: { id: string; decision: "approve" | "reject" }) =>
      api(`/automation/approvals/${id}/${decision}`, { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["approvals"] })
  });

  return (
    <section>
      <h1 className="text-3xl font-semibold">Approval center</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">
        The bot can recommend actions, but submissions and outreach stay paused until approved.
      </p>
      <div className="mt-6 grid gap-4">
        {data.length === 0 ? (
          <EmptyState title="No approvals pending">Run the match engine on a job to create an approval item.</EmptyState>
        ) : (
          data.map((item) => (
            <article key={item.id} className="panel">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-sm font-semibold uppercase tracking-wide text-brand-500">{item.action_type}</p>
                  <h2 className="mt-2 text-xl font-semibold">
                    {String(item.payload_json.title ?? "Workflow action")}
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">
                    {String(item.payload_json.company ?? "")} · Score {String(item.payload_json.score ?? "n/a")}
                  </p>
                  <p className="mt-3 text-sm text-slate-600 dark:text-slate-300">
                    {String(item.payload_json.reason ?? "Review this bot-recommended action.")}
                  </p>
                </div>
                <span className="rounded-full bg-slate-100 px-3 py-1 text-xs dark:bg-white/10">{item.status}</span>
              </div>
              {item.status === "pending" && (
                <div className="mt-5 flex flex-wrap gap-3">
                  <button className="btn-primary" onClick={() => decide.mutate({ id: item.id, decision: "approve" })}>
                    <CheckCircle2 size={18} /> Approve
                  </button>
                  <button className="btn-ghost" onClick={() => decide.mutate({ id: item.id, decision: "reject" })}>
                    <XCircle size={18} /> Reject
                  </button>
                </div>
              )}
            </article>
          ))
        )}
      </div>
    </section>
  );
}
