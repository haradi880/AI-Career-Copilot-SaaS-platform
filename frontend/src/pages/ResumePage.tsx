import { ChangeEvent, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileUp, Trash2 } from "lucide-react";
import { api, upload } from "../services/api";
import type { ResumeDocument } from "../types/api";

export function ResumePage() {
  const [fileName, setFileName] = useState("");
  const queryClient = useQueryClient();
  const { data: resumes = [] } = useQuery({ queryKey: ["resumes"], queryFn: () => api<ResumeDocument[]>("/resumes") });
  const mutation = useMutation({
    mutationFn: (file: File) => upload<ResumeDocument>("/resumes/upload", file),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["resumes"] })
  });
  const merge = useMutation({
    mutationFn: (id: string) => api(`/resumes/${id}/merge-profile`, { method: "POST" })
  });
  const remove = useMutation({
    mutationFn: (id: string) => api(`/resumes/${id}`, { method: "DELETE" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["resumes"] })
  });

  function onFile(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;
    setFileName(file.name);
    mutation.mutate(file);
  }

  return (
    <section className="grid gap-5 lg:grid-cols-[0.8fr_1fr]">
      <div className="panel">
        <h1 className="text-3xl font-semibold">Resume intelligence</h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">Upload PDF or DOCX resumes for AI extraction and profile merging.</p>
        <label className="mt-6 flex cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 p-10 text-center dark:border-white/15">
          <FileUp size={28} />
          <span className="mt-3 text-sm font-medium">{fileName || "Choose resume file"}</span>
          <input className="hidden" type="file" accept=".pdf,.docx,.txt" onChange={onFile} />
        </label>
      </div>
      <div className="panel">
        <h2 className="font-semibold">Extracted profile</h2>
        <pre className="mt-4 overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-slate-100">
          {JSON.stringify(mutation.data ?? { status: "Waiting for upload" }, null, 2)}
        </pre>
      </div>
      <div className="panel lg:col-span-2">
        <h2 className="font-semibold">Uploaded resumes</h2>
        <div className="mt-4 grid gap-3">
          {resumes.length === 0 && <p className="text-sm text-slate-500">No resumes uploaded yet.</p>}
          {resumes.map((resume) => (
            <div key={resume.id} className="rounded-lg border border-slate-200 p-4 dark:border-white/10">
              <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="font-medium">{resume.filename}</p>
                  <p className="mt-1 text-sm text-slate-500">
                    {resume.extracted_profile_json.status ?? "uploaded"} · {(resume.extracted_profile_json.skills ?? []).join(", ") || "No skills extracted"}
                  </p>
                  <p className="mt-2 line-clamp-2 text-sm text-slate-600 dark:text-slate-300">
                    {resume.extracted_profile_json.text_preview ?? ""}
                  </p>
                </div>
                <div className="flex gap-2">
                  <button className="btn-primary" onClick={() => merge.mutate(resume.id)}>Save to profile</button>
                  <button className="btn-ghost px-2" onClick={() => remove.mutate(resume.id)}><Trash2 size={16} /></button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
