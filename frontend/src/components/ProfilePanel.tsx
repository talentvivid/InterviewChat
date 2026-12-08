import { ReactNode } from "react";
import { Profile } from "../types";

interface Props {
  profile: Profile;
  onChange: (p: Profile) => void;
  onSave: () => void;
  saved: boolean;
}

const toList = (s: string) =>
  s.split(",").map((x) => x.trim()).filter(Boolean);

export function ProfilePanel({ profile, onChange, onSave, saved }: Props) {
  const set = <K extends keyof Profile>(key: K, value: Profile[K]) =>
    onChange({ ...profile, [key]: value });

  return (
    <aside className="w-80 shrink-0 overflow-y-auto border-l border-slate-200 bg-slate-50 p-4">
      <h2 className="mb-1 text-sm font-semibold text-slate-700">
        Your profile
      </h2>
      <p className="mb-4 text-xs text-slate-500">
        The engine slots these facts into every answer shape.
      </p>

      <div className="space-y-3">
        <Field label="Name">
          <input
            className={inputCls}
            value={profile.name}
            onChange={(e) => set("name", e.target.value)}
          />
        </Field>
        <Field label="Target role">
          <input
            className={inputCls}
            value={profile.target_role}
            onChange={(e) => set("target_role", e.target.value)}
          />
        </Field>
        <Field label="Years of experience">
          <input
            type="number"
            className={inputCls}
            value={profile.years_experience}
            onChange={(e) => set("years_experience", Number(e.target.value))}
          />
        </Field>
        <Field label="Education">
          <input
            className={inputCls}
            value={profile.education}
            onChange={(e) => set("education", e.target.value)}
          />
        </Field>
        <Field label="Current company">
          <input
            className={inputCls}
            value={profile.current_company}
            onChange={(e) => set("current_company", e.target.value)}
          />
        </Field>
        <Field label="Skills (comma separated)">
          <textarea
            className={inputCls}
            rows={2}
            value={profile.skills.join(", ")}
            onChange={(e) => set("skills", toList(e.target.value))}
          />
        </Field>
        <Field label="Expected salary">
          <input
            className={inputCls}
            value={profile.expected_salary}
            onChange={(e) => set("expected_salary", e.target.value)}
          />
        </Field>
        <Field label="Notice period">
          <input
            className={inputCls}
            value={profile.notice_period}
            onChange={(e) => set("notice_period", e.target.value)}
          />
        </Field>
        <Field label="Achievements (comma separated)">
          <textarea
            className={inputCls}
            rows={2}
            value={profile.achievements.join(", ")}
            onChange={(e) => set("achievements", toList(e.target.value))}
          />
        </Field>
        <Field label="Projects (comma separated)">
          <textarea
            className={inputCls}
            rows={2}
            value={profile.projects.join(", ")}
            onChange={(e) => set("projects", toList(e.target.value))}
          />
        </Field>
      </div>

      <button
        onClick={onSave}
        className="mt-4 w-full rounded-xl bg-slate-800 py-2 text-sm font-medium text-white hover:bg-slate-900"
      >
        {saved ? "Saved ✓" : "Save profile"}
      </button>
    </aside>
  );
}

const inputCls =
  "w-full rounded-lg border border-slate-300 px-2 py-1.5 text-sm outline-none focus:border-indigo-500";

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-xs font-medium text-slate-600">
        {label}
      </span>
      {children}
    </label>
  );
}
