import { useEffect, useMemo, useRef, useState } from "react";
import { Message, Profile, emptyProfile } from "./types";
import {
  ModelsResponse,
  ResumeInfo,
  getModels,
  getProfile,
  getResume,
  removeResume,
  saveProfile,
  streamChat,
  uploadResume,
} from "./api";
import { MessageBubble } from "./components/MessageBubble";
import { Composer } from "./components/Composer";
import { ProfilePanel } from "./components/ProfilePanel";
import { ResumeBar } from "./components/ResumeBar";
import { speak } from "./hooks/useSpeech";

const MODES = ["auto", "logic", "assist"] as const;
const STYLES = ["human", "crisp", "formal"] as const;

const SAMPLES = [
  "Tell me about yourself",
  "Tell me about a time you handled a conflict in your team",
  "What is the difference between an array and a linked list?",
  "What would you do if a deadline was moved up?",
  "What are your strengths and weaknesses?",
  "What is your expected salary?",
];

const uid = () => Math.random().toString(36).slice(2);

export default function App() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [profile, setProfile] = useState<Profile>(emptyProfile());
  const [mode, setMode] = useState<(typeof MODES)[number]>("auto");
  const [style, setStyle] = useState<(typeof STYLES)[number]>("human");
  const [model, setModel] = useState("auto");
  const [models, setModels] = useState<ModelsResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [showProfile, setShowProfile] = useState(true);
  const [resume, setResume] = useState<ResumeInfo | null>(null);
  const [uploading, setUploading] = useState(false);
  const [resumeError, setResumeError] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    getProfile().then(setProfile).catch(() => {});
    getModels().then(setModels).catch(() => {});
    getResume().then(setResume).catch(() => {});
  }, []);

  const onUploadResume = async (file: File) => {
    setUploading(true);
    setResumeError("");
    try {
      setResume(await uploadResume(file));
    } catch (e) {
      setResumeError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const onRemoveResume = async () => {
    setResumeError("");
    try {
      await removeResume();
      setResume(null);
    } catch (e) {
      setResumeError(e instanceof Error ? e.message : "Could not remove");
    }
  };

  useEffect(() => {
    scrollRef.current?.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }, [messages]);

  const onSave = async () => {
    await saveProfile(profile);
    setSaved(true);
    setTimeout(() => setSaved(false), 1500);
  };

  const send = async (text: string) => {
    if (busy) return;
    setBusy(true);
    const assistantId = uid();
    setMessages((m) => [
      ...m,
      { id: uid(), role: "user", text },
      { id: assistantId, role: "assistant", text: "", streaming: true },
    ]);

    const patch = (updater: (msg: Message) => Message) =>
      setMessages((m) => m.map((msg) => (msg.id === assistantId ? updater(msg) : msg)));

    let finalText = "";
    try {
      await streamChat(text, mode, style, model, (e) => {
        if (e.type === "meta") {
          patch((msg) => ({ ...msg, meta: e }));
        } else if (e.type === "token") {
          finalText += e.text;
          patch((msg) => ({ ...msg, text: msg.text + e.text }));
        } else if (e.type === "done") {
          patch((msg) => ({ ...msg, streaming: false }));
        }
      });
    } catch {
      patch((msg) => ({
        ...msg,
        streaming: false,
        text: msg.text || "Could not reach the engine. Is the backend running?",
      }));
    } finally {
      patch((msg) => ({ ...msg, streaming: false }));
      setBusy(false);
      if (autoSpeak && finalText) speak(finalText);
    }
  };

  const empty = useMemo(() => messages.length === 0, [messages]);

  return (
    <div className="flex h-full flex-col bg-slate-100">
      <header className="flex items-center justify-between border-b border-slate-200 bg-white px-4 py-3">
        <div>
          <h1 className="text-base font-semibold text-slate-800">
            Interview Coach
          </h1>
          <p className="text-xs text-slate-500">
            Deterministic answer shapes, personalized to you.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <label className="flex items-center gap-1 text-xs text-slate-600">
            <input
              type="checkbox"
              checked={autoSpeak}
              onChange={(e) => setAutoSpeak(e.target.checked)}
            />
            Speak answers
          </label>

          {models && (
            <select
              value={model}
              onChange={(e) => setModel(e.target.value)}
              title="Model (which language model writes the answer)"
              className="max-w-[16rem] rounded-lg border border-slate-300 bg-white px-2 py-1 text-xs text-slate-600"
            >
              <option value="auto">auto (default)</option>
              {models.providers.map((p) => (
                <optgroup
                  key={p.provider}
                  label={`${p.label}${p.available ? "" : " — not configured"}`}
                >
                  {p.models.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}
                    </option>
                  ))}
                </optgroup>
              ))}
            </select>
          )}

          <div
            className="flex overflow-hidden rounded-lg border border-slate-300 text-xs"
            title="Answer voice (style)"
          >
            {STYLES.map((s) => (
              <button
                key={s}
                onClick={() => setStyle(s)}
                className={`px-2 py-1 ${
                  style === s ? "bg-slate-700 text-white" : "bg-white text-slate-600"
                }`}
              >
                {s}
              </button>
            ))}
          </div>

          <div className="flex overflow-hidden rounded-lg border border-slate-300 text-xs">
            {MODES.map((m) => (
              <button
                key={m}
                onClick={() => setMode(m)}
                className={`px-2 py-1 ${
                  mode === m ? "bg-indigo-600 text-white" : "bg-white text-slate-600"
                }`}
              >
                {m}
              </button>
            ))}
          </div>

          <button
            onClick={() => setShowProfile((v) => !v)}
            className="rounded-lg border border-slate-300 px-2 py-1 text-xs text-slate-600"
          >
            {showProfile ? "Hide profile" : "Profile"}
          </button>
        </div>
      </header>

      <div className="flex min-h-0 flex-1">
        <div className="flex min-w-0 flex-1 flex-col">
          <div ref={scrollRef} className="flex-1 space-y-4 overflow-y-auto p-4">
            {empty && (
              <div className="mx-auto max-w-lg pt-10 text-center">
                <p className="mb-3 text-sm text-slate-500">
                  Ask a question by voice or text. Try one:
                </p>
                <div className="flex flex-wrap justify-center gap-2">
                  {SAMPLES.map((s) => (
                    <button
                      key={s}
                      onClick={() => send(s)}
                      className="rounded-full border border-slate-300 bg-white px-3 py-1 text-xs text-slate-700 hover:border-indigo-400"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}
            {messages.map((m) => (
              <MessageBubble key={m.id} message={m} />
            ))}
          </div>

          <ResumeBar
            resume={resume}
            uploading={uploading}
            error={resumeError}
            onUpload={onUploadResume}
            onRemove={onRemoveResume}
          />
          <Composer onSend={send} disabled={busy} />
        </div>

        {showProfile && (
          <ProfilePanel
            profile={profile}
            onChange={setProfile}
            onSave={onSave}
            saved={saved}
          />
        )}
      </div>
    </div>
  );
}
