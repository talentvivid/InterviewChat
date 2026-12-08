import { Profile } from "./types";

export type StreamEvent =
  | {
      type: "meta";
      intent: string;
      intent_label: string;
      confidence: number;
      signals: string[];
      pattern: string;
      mode_used: string;
      style: string;
      provider?: string;
      model?: string;
    }
  | { type: "token"; text: string }
  | { type: "done" };

export interface ModelInfo {
  id: string;
  label: string;
}

export interface ProviderModels {
  provider: string;
  label: string;
  available: boolean;
  default_model: string;
  models: ModelInfo[];
}

export interface ModelsResponse {
  default: string;
  active_provider: string;
  active_model: string;
  providers: ProviderModels[];
}

export async function getModels(): Promise<ModelsResponse> {
  const r = await fetch("/api/models");
  if (!r.ok) throw new Error("Failed to load models");
  return r.json();
}

export interface ResumeInfo {
  filename: string;
  chars: number;
  uploaded_at: string;
  preview: string;
}

export async function getResume(): Promise<ResumeInfo | null> {
  const r = await fetch("/api/resume");
  if (!r.ok) throw new Error("Failed to load resume");
  return r.json();
}

export async function uploadResume(file: File): Promise<ResumeInfo> {
  const form = new FormData();
  form.append("file", file);
  const r = await fetch("/api/resume", { method: "POST", body: form });
  if (!r.ok) {
    const detail = await r.json().catch(() => ({}));
    throw new Error(detail.detail || "Upload failed");
  }
  return r.json();
}

export async function removeResume(): Promise<void> {
  const r = await fetch("/api/resume", { method: "DELETE" });
  if (!r.ok) throw new Error("Failed to remove resume");
}

export async function getProfile(): Promise<Profile> {
  const r = await fetch("/api/profile");
  if (!r.ok) throw new Error("Failed to load profile");
  return r.json();
}

export async function saveProfile(profile: Profile): Promise<Profile> {
  const r = await fetch("/api/profile", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  if (!r.ok) throw new Error("Failed to save profile");
  return r.json();
}

export async function streamChat(
  message: string,
  mode: string,
  style: string,
  model: string,
  onEvent: (e: StreamEvent) => void,
  signal?: AbortSignal
): Promise<void> {
  const r = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, mode, style, model: model || undefined }),
    signal,
  });
  if (!r.ok || !r.body) throw new Error("Stream failed");

  const reader = r.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    let idx: number;
    while ((idx = buffer.indexOf("\n\n")) !== -1) {
      const block = buffer.slice(0, idx).trim();
      buffer = buffer.slice(idx + 2);
      if (!block.startsWith("data:")) continue;
      const json = block.slice(5).trim();
      if (!json) continue;
      try {
        onEvent(JSON.parse(json) as StreamEvent);
      } catch {
        // ignore malformed chunk
      }
    }
  }
}
