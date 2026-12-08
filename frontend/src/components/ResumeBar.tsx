import { useRef, useState } from "react";
import { ResumeInfo } from "../api";

interface Props {
  resume: ResumeInfo | null;
  uploading: boolean;
  error: string;
  onUpload: (file: File) => void;
  onRemove: () => void;
}

export function ResumeBar({ resume, uploading, error, onUpload, onRemove }: Props) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [drag, setDrag] = useState(false);

  const pick = (files: FileList | null) => {
    const f = files?.[0];
    if (f) onUpload(f);
  };

  return (
    <div
      className="border-t border-slate-200 bg-white px-3 pt-2"
      onDragOver={(e) => {
        e.preventDefault();
        setDrag(true);
      }}
      onDragLeave={() => setDrag(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDrag(false);
        pick(e.dataTransfer.files);
      }}
    >
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <button
          onClick={() => inputRef.current?.click()}
          disabled={uploading}
          className={`rounded-lg border px-2 py-1 transition disabled:opacity-40 ${
            drag
              ? "border-indigo-400 bg-indigo-50 text-indigo-700"
              : "border-slate-300 text-slate-600 hover:border-indigo-400"
          }`}
        >
          {uploading ? "Uploading…" : "📎 Attach resume"}
        </button>
        <input
          ref={inputRef}
          type="file"
          accept=".pdf,.docx,.txt,.md,.markdown,.csv"
          className="hidden"
          onChange={(e) => {
            pick(e.target.files);
            e.target.value = "";
          }}
        />

        {resume ? (
          <span className="flex items-center gap-2 rounded-full bg-emerald-50 px-2 py-0.5 text-emerald-700">
            <span
              className="max-w-[22rem] truncate"
              title={resume.preview || resume.filename}
            >
              {resume.filename} · {resume.chars.toLocaleString()} chars
            </span>
            <button
              onClick={onRemove}
              className="hover:text-emerald-900"
              title="Remove resume"
            >
              ✕
            </button>
          </span>
        ) : (
          <span className="text-slate-400">
            {error ? (
              <span className="text-red-500">{error}</span>
            ) : (
              "No resume attached — attach one to ground answers in your real projects."
            )}
          </span>
        )}
        {resume && error && <span className="text-red-500">{error}</span>}
      </div>
    </div>
  );
}
