import { Message } from "../types";
import { speak } from "../hooks/useSpeech";

export function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";
  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm shadow-sm ${
          isUser
            ? "bg-indigo-600 text-white"
            : "bg-white text-slate-800 border border-slate-200"
        }`}
      >
        {!isUser && message.meta && <MetaRow meta={message.meta} />}
        <div className="whitespace-pre-wrap leading-relaxed">
          {message.text}
          {message.streaming && <span className="ml-0.5 animate-pulse">▋</span>}
        </div>
        {!isUser && !message.streaming && message.text && (
          <button
            onClick={() => speak(message.text)}
            className="mt-2 text-xs text-indigo-600 hover:underline"
          >
            Speak
          </button>
        )}
      </div>
    </div>
  );
}

function MetaRow({ meta }: { meta: NonNullable<Message["meta"]> }) {
  return (
    <div className="mb-2 flex flex-wrap items-center gap-2 text-[11px]">
      <span className="rounded-full bg-indigo-50 px-2 py-0.5 font-medium text-indigo-700">
        {meta.intent_label}
      </span>
      <span className="rounded-full bg-slate-100 px-2 py-0.5 text-slate-600">
        pattern: {meta.pattern}
      </span>
      <span className="rounded-full bg-slate-100 px-2 py-0.5 text-slate-600">
        style: {meta.style}
      </span>
      <span className="rounded-full bg-slate-100 px-2 py-0.5 text-slate-600">
        {Math.round(meta.confidence * 100)}%
      </span>
      <span
        className={`rounded-full px-2 py-0.5 ${
          meta.mode_used === "assist"
            ? "bg-emerald-50 text-emerald-700"
            : "bg-amber-50 text-amber-700"
        }`}
      >
        {meta.mode_used}
      </span>
      {meta.mode_used === "assist" && meta.model && (
        <span
          className="max-w-[16rem] truncate rounded-full bg-slate-100 px-2 py-0.5 text-slate-600"
          title={meta.model}
        >
          {meta.model}
        </span>
      )}
    </div>
  );
}
