import type { ReactNode } from "react";

export function MetricCard({ label, value, icon }: { label: string; value: string | number; icon: ReactNode }) {
  return (
    <div className="panel">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
          <p className="mt-2 text-3xl font-semibold text-slate-950 dark:text-white">{value}</p>
        </div>
        <div className="rounded-lg bg-brand-500/10 p-3 text-brand-500">{icon}</div>
      </div>
    </div>
  );
}

