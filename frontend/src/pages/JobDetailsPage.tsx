import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bookmark, BookmarkCheck, Trash2 } from "lucide-react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../services/api";
import type { Job, JobUnderstanding, MatchDecision } from "../types/api";

export function JobDetailsPage() {
  const { jobId } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { data = [] } = useQuery({ queryKey: ["jobs", ""], queryFn: () => api<Job[]>("/jobs") });
  const job = data.find((item) => item.id === jobId);
  const understand = useMutation({ mutationFn: () => api<JobUnderstanding>(`/jobs/${jobId}/understand`, { method: "POST" }) });
  const match = useMutation({ mutationFn: () => api<MatchDecision>(`/jobs/${jobId}/match`, { method: "POST" }) });
  const recruiter = useMutation({ mutationFn: () => api(`/jobs/${jobId}/recruiter`, { method: "POST" }) });
  const save = useMutation({
    mutationFn: () => api<Job>(`/jobs/${jobId}/${job?.status === "saved" ? "unsave" : "save"}`, { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });
  const remove = useMutation({
    mutationFn: () => api(`/jobs/${jobId}`, { method: "DELETE" }),
    onSuccess: () => navigate("/app/jobs")
  });
  const outreach = useMutation({
    mutationFn: () => api("/outreach/generate", { method: "POST", body: JSON.stringify({ job_id: jobId, channel: "email" }) }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["outreach"] })
  });

  if (!job) return <div className="panel">Job not found or still loading.</div>;

  return (
    <section className="grid gap-5 lg:grid-cols-[1fr_0.7fr]">
      <div className="panel">
        <p className="text-sm text-slate-500">{job.company || "Unknown company"}</p>
        <h1 className="mt-2 text-3xl font-semibold">{job.title}</h1>
        <p className="mt-2 text-sm text-slate-500">{job.location || "Location not found"} · {job.salary || "Salary not listed"}</p>
        <div className="mt-5 flex flex-wrap gap-3">
          <button className="btn-primary" onClick={() => save.mutate()}>
            {job.status === "saved" ? <BookmarkCheck size={16} /> : <Bookmark size={16} />}
            {job.status === "saved" ? "Unsave" : "Save job"}
          </button>
          <button className="btn-ghost" onClick={() => remove.mutate()}>
            <Trash2 size={16} /> Delete
          </button>
        </div>
        <p className="mt-6 whitespace-pre-wrap text-sm leading-7 text-slate-600 dark:text-slate-300">
          {job.description || "No description was captured for this older job. Run a new LinkedIn search to save enriched descriptions."}
        </p>
      </div>
      <aside className="space-y-4">
        <div className="panel">
          <h2 className="font-semibold">Job understanding</h2>
          <div className="mt-4 grid gap-2">
            <button className="btn-primary w-full" onClick={() => understand.mutate()}>Extract requirements</button>
            <button className="btn-ghost w-full" onClick={() => match.mutate()}>Run match engine</button>
            <button className="btn-ghost w-full" onClick={() => recruiter.mutate()}>Find recruiter</button>
          </div>
          <pre className="mt-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-white">
            {JSON.stringify({ understanding: understand.data, match: match.data, recruiter: recruiter.data }, null, 2)}
          </pre>
        </div>
        <div className="panel">
          <h2 className="font-semibold">Recruiter outreach</h2>
          <button className="btn-ghost mt-4 w-full" onClick={() => outreach.mutate()}>Generate approved draft</button>
        </div>
      </aside>
    </section>
  );
}
