import { useQuery } from "@tanstack/react-query";
import { BarChart3, BriefcaseBusiness, Mail, MessageSquare, Send, Users } from "lucide-react";
import { MetricCard } from "../components/ui/MetricCard";
import { api } from "../services/api";
import type { AnalyticsSummary } from "../types/api";

export function AnalyticsPage() {
  const { data } = useQuery({ queryKey: ["analytics-summary"], queryFn: () => api<AnalyticsSummary>("/analytics/summary") });
  const s = data ?? {
    jobs_discovered: 0,
    jobs_reviewed: 0,
    applications_tracked: 0,
    outreach_drafts_created: 0,
    responses_received: 0,
    interview_pipeline: 0
  };
  return (
    <section>
      <h1 className="text-3xl font-semibold">Analytics</h1>
      <div className="mt-6 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <MetricCard label="Discovered" value={s.jobs_discovered} icon={<BriefcaseBusiness />} />
        <MetricCard label="Reviewed" value={s.jobs_reviewed} icon={<BarChart3 />} />
        <MetricCard label="Applications" value={s.applications_tracked} icon={<Send />} />
        <MetricCard label="Drafts" value={s.outreach_drafts_created} icon={<Mail />} />
        <MetricCard label="Responses" value={s.responses_received} icon={<MessageSquare />} />
        <MetricCard label="Interviews" value={s.interview_pipeline} icon={<Users />} />
      </div>
    </section>
  );
}

