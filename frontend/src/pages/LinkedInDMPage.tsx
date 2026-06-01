import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { api } from "../services/api";

export function LinkedInDMPage() {
  const [template, setTemplate] = useState(
    "Hi {name}, thanks for connecting. I am exploring AI/ML engineering opportunities and would be glad to stay in touch."
  );
  const queryClient = useQueryClient();
  const prepare = useMutation({
    mutationFn: () =>
      api<{ approvals_created: number; mode: string; candidates: unknown[] }>("/automation/linkedin/connection-dms", {
        method: "POST",
        body: JSON.stringify({ limit: 10, message_template: template })
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["approvals"] })
  });

  return (
    <section className="panel">
      <h1 className="text-3xl font-semibold">LinkedIn connection DMs</h1>
      <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
        Prepare accept-and-DM approval items for pending LinkedIn invitations. The bot does not send without approval.
      </p>
      <textarea className="field mt-5 min-h-32" value={template} onChange={(event) => setTemplate(event.target.value)} />
      <button className="btn-primary mt-4" onClick={() => prepare.mutate()}>
        {prepare.isPending ? "Preparing..." : "Prepare approval queue"}
      </button>
      {prepare.data && (
        <pre className="mt-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-white">
          {JSON.stringify(prepare.data, null, 2)}
        </pre>
      )}
    </section>
  );
}
