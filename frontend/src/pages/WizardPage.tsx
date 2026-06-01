import { FormEvent } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { api } from "../services/api";
import type { CareerProfile } from "../types/api";

export function WizardPage() {
  const { data } = useQuery({ queryKey: ["career-profile"], queryFn: () => api<CareerProfile>("/career-profile") });
  const mutation = useMutation({
    mutationFn: (payload: Record<string, unknown>) =>
      api<CareerProfile>("/career-profile", {
        method: "PUT",
        body: JSON.stringify({ career_profile_json: payload })
      })
  });
  const brain = useMutation({
    mutationFn: () =>
      api<CareerProfile>("/career-profile/brain", {
        method: "POST",
        body: JSON.stringify({
          resume_text: "",
          linkedin_url: "",
          user_settings: data?.career_profile_json ?? {}
        })
      })
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    mutation.mutate({
      target_job_titles: String(form.get("titles")).split(",").map((item) => item.trim()).filter(Boolean),
      skills: String(form.get("skills")).split(",").map((item) => item.trim()).filter(Boolean),
      countries: String(form.get("countries")).split(",").map((item) => item.trim()).filter(Boolean),
      work_modes: [String(form.get("work_mode"))],
      experience_level: String(form.get("experience")),
      visa_sponsorship: form.get("visa") === "on",
      job_sources: ["Greenhouse", "Lever", "Ashby", "LinkedIn", "Indeed", "Wellfound"],
      outreach_preferences: { tone: String(form.get("tone")) }
    });
  }

  const current = data?.career_profile_json ?? {};
  return (
    <form onSubmit={submit} className="panel max-w-4xl">
      <h1 className="text-3xl font-semibold">Career preferences</h1>
      <div className="mt-6 grid gap-4 md:grid-cols-2">
        <input className="field" name="titles" placeholder="Target titles" defaultValue={String(current.target_job_titles ?? "")} />
        <input className="field" name="skills" placeholder="Skills" defaultValue={String(current.skills ?? "")} />
        <input className="field" name="countries" placeholder="Countries" defaultValue={String(current.countries ?? "")} />
        <select className="field" name="work_mode" defaultValue="remote">
          <option value="remote">Remote</option>
          <option value="hybrid">Hybrid</option>
          <option value="onsite">Onsite</option>
        </select>
        <input className="field" name="experience" placeholder="Experience level" />
        <input className="field" name="tone" placeholder="Outreach tone" defaultValue="professional, warm, concise" />
      </div>
      <label className="mt-4 flex items-center gap-2 text-sm">
        <input name="visa" type="checkbox" /> Needs visa sponsorship
      </label>
      <div className="mt-6 flex flex-wrap gap-3">
        <button className="btn-primary" type="submit">{mutation.isPending ? "Saving..." : "Save preferences"}</button>
        <button className="btn-ghost" type="button" onClick={() => brain.mutate()}>
          {brain.isPending ? "Building brain..." : "Build career brain"}
        </button>
      </div>
      {brain.data && (
        <pre className="mt-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-white">
          {JSON.stringify(brain.data.career_profile_json, null, 2)}
        </pre>
      )}
    </form>
  );
}
