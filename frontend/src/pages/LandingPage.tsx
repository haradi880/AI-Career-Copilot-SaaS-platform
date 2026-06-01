import { motion } from "framer-motion";
import { ArrowRight, Bot, CheckCircle2, ShieldCheck } from "lucide-react";
import { Link } from "react-router-dom";

export function LandingPage() {
  return (
    <main className="min-h-screen bg-cloud text-slate-950 dark:bg-slate-950 dark:text-white">
      <section className="relative overflow-hidden px-6 py-8">
        <div className="mx-auto flex max-w-7xl items-center justify-between">
          <div className="flex items-center gap-3 font-semibold">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-slate-950 text-white dark:bg-white dark:text-slate-950">
              <Bot size={20} />
            </div>
            AI Career Copilot
          </div>
          <Link className="btn-primary" to="/login">
            Open app <ArrowRight size={18} />
          </Link>
        </div>
        <div className="mx-auto grid max-w-7xl gap-10 py-20 lg:grid-cols-[1fr_0.9fr] lg:items-center">
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }}>
            <h1 className="max-w-3xl text-5xl font-semibold tracking-normal sm:text-7xl">
              AI Career Copilot
            </h1>
            <p className="mt-6 max-w-2xl text-lg leading-8 text-slate-600 dark:text-slate-300">
              Discover roles, score fit, organize recruiter outreach, and run approval-gated browser workflows from one enterprise-grade workspace.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link className="btn-primary" to="/login">Start workspace</Link>
              <a className="btn-ghost" href="#platform">View platform</a>
            </div>
          </motion.div>
          <div id="platform" className="glass rounded-xl p-4">
            <div className="rounded-lg bg-slate-950 p-5 text-white dark:bg-slate-900">
              <div className="grid gap-3">
                {["92% FastAPI GenAI role", "Approval required before submit", "3 recruiter drafts ready"].map((item) => (
                  <div key={item} className="flex items-center gap-3 rounded-lg bg-white/10 p-4">
                    <CheckCircle2 className="text-mint" size={20} />
                    <span>{item}</span>
                  </div>
                ))}
              </div>
              <div className="mt-5 flex items-center gap-2 text-sm text-slate-300">
                <ShieldCheck size={18} /> Audited, tenant-isolated, human-approved
              </div>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}

