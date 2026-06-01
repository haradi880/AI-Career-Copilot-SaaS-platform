import { useQuery } from "@tanstack/react-query";
import { BarChart3, BriefcaseBusiness, Mail, Target } from "lucide-react";
import { MetricCard } from "../components/ui/MetricCard";
import { api } from "../services/api";
import type { AnalyticsSummary } from "../types/api";

export function DashboardPage() {
  const { data, isLoading } = useQuery({
    queryKey: ["analytics-summary"],
    queryFn: () => api<AnalyticsSummary>("/analytics/summary")
  });
  const summary = data ?? {
    jobs_discovered: 0,
    jobs_reviewed: 0,
    applications_tracked: 0,
    outreach_drafts_created: 0,
    responses_received: 0,
    interview_pipeline: 0
  };

  return (
    <section>
      <h1 className="text-3xl font-semibold">Command center</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">Pipeline health, recommended jobs, and approved automation at a glance.</p>
      <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard label="Jobs discovered" value={isLoading ? "..." : summary.jobs_discovered} icon={<BriefcaseBusiness />} />
        <MetricCard label="Jobs reviewed" value={summary.jobs_reviewed} icon={<Target />} />
        <MetricCard label="Outreach drafts" value={summary.outreach_drafts_created} icon={<Mail />} />
        <MetricCard label="Interviews" value={summary.interview_pipeline} icon={<BarChart3 />} />
      </div>
      <div className="mt-6 grid gap-4 lg:grid-cols-2">
        <div className="panel">
          <h2 className="font-semibold">Approval queue</h2>
          <p className="mt-4 text-sm text-slate-500 dark:text-slate-400">Browser actions and outreach sending remain paused until a user approves them.</p>
        </div>
        <div className="panel">
          <h2 className="font-semibold">Learning signals</h2>
          <p className="mt-4 text-sm text-slate-500 dark:text-slate-400">Approvals, ignores, responses, and interviews will tune future recommendations.</p>
        </div>
      </div>
    </section>
  );
}

