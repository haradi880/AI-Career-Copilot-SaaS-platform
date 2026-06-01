import { FormEvent, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Bookmark, BookmarkCheck, Search, Trash2 } from "lucide-react";
import { EmptyState } from "../components/ui/EmptyState";
import { api } from "../services/api";
import type { Job } from "../types/api";
import type { LinkedInSearchResponse } from "../types/api";

export function JobDiscoveryPage() {
  const [q, setQ] = useState("");
  const [keywords, setKeywords] = useState("AI Engineer");
  const [location, setLocation] = useState("Remote");
  const queryClient = useQueryClient();
  const { data = [], isLoading } = useQuery({ queryKey: ["jobs", q], queryFn: () => api<Job[]>(`/jobs?q=${encodeURIComponent(q)}`) });
  const createJob = useMutation({
    mutationFn: (payload: Record<string, unknown>) => api<Job>("/jobs", { method: "POST", body: JSON.stringify(payload) }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });
  const linkedin = useMutation({
    mutationFn: (payload: Record<string, unknown>) =>
      api<LinkedInSearchResponse>("/automation/linkedin/search", { method: "POST", body: JSON.stringify(payload) }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });
  const clearJobs = useMutation({
    mutationFn: () => api<{ affected: number }>("/jobs?include_saved=false", { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });
  const clearHistory = useMutation({
    mutationFn: () => api<{ affected: number }>("/automation/search-history", { method: "DELETE" })
  });
  const saveJob = useMutation({
    mutationFn: ({ id, saved }: { id: string; saved: boolean }) =>
      api<Job>(`/jobs/${id}/${saved ? "save" : "unsave"}`, { method: "POST" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });
  const deleteJob = useMutation({
    mutationFn: (id: string) => api(`/jobs/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["jobs"] })
  });

  function addSample(event: FormEvent) {
    event.preventDefault();
    createJob.mutate({
      source: "Greenhouse",
      title: "Senior AI Platform Engineer",
      company: "Northstar Labs",
      description: "Python, FastAPI, PostgreSQL, Redis, LangGraph, and production GenAI systems.",
      location: "United States Remote",
      url: "https://example.com/jobs/ai-platform-engineer",
      salary: "$160k-$210k",
      posted_date: "2026-05-31"
    });
  }

  return (
    <section>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-semibold">Job discovery</h1>
          <p className="mt-2 text-slate-500 dark:text-slate-400">Connector-first discovery with AI scoring and review queues.</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <form onSubmit={addSample}>
            <button className="btn-primary">Add sample job</button>
          </form>
          <button
            className="btn-ghost"
            onClick={() => clearJobs.mutate()}
          >
            <Trash2 size={16} /> Clear discovered
          </button>
          <button className="btn-ghost" onClick={() => clearHistory.mutate()}>Clear history</button>
        </div>
      </div>
      <div className="panel mt-6">
        <div className="grid gap-3 md:grid-cols-[1fr_1fr_auto]">
          <input className="field" value={keywords} onChange={(event) => setKeywords(event.target.value)} placeholder="LinkedIn keywords" />
          <input className="field" value={location} onChange={(event) => setLocation(event.target.value)} placeholder="Location" />
          <button className="btn-primary" onClick={() => linkedin.mutate({ keywords, location, limit: 10 })}>
            <Search size={16} /> {linkedin.isPending ? "Searching..." : "Search LinkedIn"}
          </button>
        </div>
      </div>
      {linkedin.data && (
        <div className="panel mt-4 text-sm">
          Saved {linkedin.data.jobs_saved} LinkedIn jobs using {linkedin.data.mode} mode.
          {linkedin.data.screenshot_path && <span className="ml-2 text-slate-500">Screenshot: {linkedin.data.screenshot_path}</span>}
        </div>
      )}
      <div className="panel mt-6">
        <input className="field" value={q} onChange={(event) => setQ(event.target.value)} placeholder="Filter by title or company" />
        <div className="mt-4 overflow-x-auto">
          {isLoading ? (
            <p className="text-sm text-slate-500">Loading jobs...</p>
          ) : data.length === 0 ? (
            <EmptyState title="No jobs yet">Add a sample job or connect a source to start scoring opportunities.</EmptyState>
          ) : (
            <table className="w-full min-w-[720px] text-left text-sm">
              <thead className="text-slate-500">
                <tr>
                  <th className="py-3">Role</th>
                  <th>Company</th>
                  <th>Location</th>
                  <th>Source</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {data.map((job) => (
                  <tr key={job.id} className="border-t border-slate-200 dark:border-white/10">
                    <td className="py-3 font-medium"><Link to={`/app/jobs/${job.id}`}>{job.title}</Link></td>
                    <td>{job.company || "Unknown"}</td>
                    <td>{job.location || "Needs enrichment"}</td>
                    <td>{job.source}</td>
                    <td><span className="rounded-full bg-brand-500/10 px-2 py-1 text-xs text-brand-500">{job.status}</span></td>
                    <td>
                      <div className="flex gap-2">
                        <button className="btn-ghost px-2" onClick={() => saveJob.mutate({ id: job.id, saved: job.status !== "saved" })}>
                          {job.status === "saved" ? <BookmarkCheck size={16} /> : <Bookmark size={16} />}
                        </button>
                        <button className="btn-ghost px-2" onClick={() => deleteJob.mutate(job.id)}>
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </section>
  );
}
