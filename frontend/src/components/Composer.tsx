import { useRef, useState } from "react";
import { useSpeech } from "../hooks/useSpeech";

interface Props {
  onSend: (text: string) => void;
  disabled?: boolean;
}

export function Composer({ onSend, disabled }: Props) {
  const [text, setText] = useState("");
  const areaRef = useRef<HTMLTextAreaElement>(null);

  const { supported, listening, interim, error, start, stop } = useSpeech(
    (final) => {
      setText((prev) => (prev ? prev + " " + final : final));
      areaRef.current?.focus();
    }
  );

  const submit = () => {
    const value = text.trim();
    if (!value || disabled) return;
    onSend(value);
    setText("");
  };

  return (
    <div className="border-t border-slate-200 bg-white p-3">
      {interim && (
        <div className="mb-2 text-xs italic text-slate-400">…{interim}</div>
      )}
      <div className="flex items-end gap-2">
        <textarea
          ref={areaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              submit();
            }
          }}
          rows={2}
          placeholder="Type an interview question, or press the mic and speak…"
          className="flex-1 resize-none rounded-xl border border-slate-300 px-3 py-2 text-sm outline-none focus:border-indigo-500"
        />

        <button
          onClick={listening ? stop : start}
          disabled={!supported || disabled}
          title={
            supported
              ? listening
                ? "Stop recording"
                : "Voice input"
              : "Voice input not supported in this browser"
          }
          className={`grid h-11 w-11 place-items-center rounded-full text-white transition ${
            listening ? "bg-red-500 animate-pulse" : "bg-slate-600 hover:bg-slate-700"
          } disabled:cursor-not-allowed disabled:opacity-40`}
        >
          <MicIcon />
        </button>

        <button
          onClick={submit}
          disabled={disabled}
          className="h-11 rounded-xl bg-indigo-600 px-5 text-sm font-medium text-white transition hover:bg-indigo-700 disabled:opacity-40"
        >
          Send
        </button>
      </div>
      {error && <div className="mt-1 text-xs text-red-500">Mic: {error}</div>}
      {!supported && (
        <div className="mt-1 text-xs text-amber-600">
          Voice input needs Chrome or Edge.
        </div>
      )}
    </div>
  );
}

function MicIcon() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
      <path d="M12 14a3 3 0 0 0 3-3V5a3 3 0 1 0-6 0v6a3 3 0 0 0 3 3z" />
      <path d="M19 11a1 1 0 1 0-2 0 5 5 0 0 1-10 0 1 1 0 1 0-2 0 7 7 0 0 0 6 6.92V21h2v-3.08A7 7 0 0 0 19 11z" />
    </svg>
  );
}
