"""Model backends.

Providers: Ollama (local, open-source), OpenRouter and Groq (OpenAI-compatible
cloud). Whichever is used, the model only *writes* the answer following the
shape the deterministic logic layer already chose - it never decides the shape.
The voice/style comes from app/prompts.py.
"""
from __future__ import annotations

import json
import time
from typing import Iterator, Optional

import httpx

from . import config, model_catalog, prompts

_AVAIL: dict[str, float | bool] = {"ts": 0.0, "ok": False}


def resolve_provider() -> str:
    p = config.LLM_PROVIDER
    if p != "auto":
        return p
    if _probe_ollama():
        return "ollama"
    if config.OPENROUTER_API_KEY:
        return "openrouter"
    if config.GROQ_API_KEY:
        return "groq"
    return "none"


def target(
    provider: Optional[str] = None, model: Optional[str] = None
) -> tuple[str, Optional[str]]:
    """Resolve which (provider, model) a request should use.

    An explicit provider wins. Otherwise a model id is matched to its provider
    via the catalog. With neither, fall back to the auto-resolved provider and
    its configured default model.
    """
    if provider in ("ollama", "openrouter", "groq"):
        return provider, model
    if model:
        inferred = model_catalog.provider_of(model)
        if inferred:
            return inferred, model
        # Unknown model id: keep the caller's provider choice.
        return resolve_provider(), model
    return resolve_provider(), None


def _probe_ollama(timeout: float = 1.5) -> bool:
    try:
        r = httpx.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=timeout)
        return r.status_code == 200
    except Exception:
        return False


def is_available(force: bool = False, provider: Optional[str] = None) -> bool:
    provider = provider or resolve_provider()
    if provider == "ollama":
        now = time.monotonic()
        if not force and (now - float(_AVAIL["ts"])) < config.OLLAMA_PROBE_TTL:
            return bool(_AVAIL["ok"])
        ok = _probe_ollama()
        _AVAIL["ts"], _AVAIL["ok"] = now, ok
        return ok
    if provider == "openrouter":
        return bool(config.OPENROUTER_API_KEY)
    if provider == "groq":
        return bool(config.GROQ_API_KEY)
    return False


def _style(style: Optional[str]) -> str:
    return style or config.ANSWER_STYLE


def _messages(prompt: str, max_sentences: int, style: str) -> list[dict]:
    system = prompts.system_prompt(style)
    user = f"{prompt}\n\n(Keep the answer to at most {max_sentences} sentences.)"
    return [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]


def _temperature(style: str) -> float:
    return prompts.temperature(style)


# --- Ollama -----------------------------------------------------------------

def _ollama_payload(messages: list[dict], stream: bool, style: str, model: Optional[str]) -> dict:
    return {
        "model": model or config.OLLAMA_MODEL,
        "messages": messages,
        "stream": stream,
        "options": {"temperature": _temperature(style), "num_predict": 400},
    }


def _ollama_generate(prompt: str, max_sentences: int, style: str, model: Optional[str] = None) -> Optional[str]:
    try:
        r = httpx.post(
            f"{config.OLLAMA_BASE_URL}/api/chat",
            json=_ollama_payload(_messages(prompt, max_sentences, style), False, style, model),
            timeout=60,
        )
        r.raise_for_status()
        return r.json().get("message", {}).get("content", "").strip() or None
    except Exception:
        return None


def _ollama_stream(prompt: str, max_sentences: int, style: str, model: Optional[str] = None) -> Iterator[str]:
    with httpx.stream(
        "POST",
        f"{config.OLLAMA_BASE_URL}/api/chat",
        json=_ollama_payload(_messages(prompt, max_sentences, style), True, style, model),
        timeout=90,
    ) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line:
                continue
            try:
                chunk = json.loads(line)
            except json.JSONDecodeError:
                continue
            token = chunk.get("message", {}).get("content")
            if token:
                yield token


# --- OpenRouter / Groq (OpenAI-compatible) ----------------------------------

def _cloud_cfg(provider: str, model: Optional[str] = None) -> tuple[str, str, str, dict]:
    if provider == "openrouter":
        return (
            config.OPENROUTER_BASE_URL,
            config.OPENROUTER_API_KEY,
            model or config.OPENROUTER_MODEL,
            {"HTTP-Referer": "https://localhost", "X-Title": "Interview Coach"},
        )
    return config.GROQ_BASE_URL, config.GROQ_API_KEY, model or config.GROQ_MODEL, {}


def _cloud_body(prompt: str, max_sentences: int, style: str, provider: str, stream: bool, model: Optional[str] = None) -> dict:
    _, _, resolved_model, _ = _cloud_cfg(provider, model)
    return {
        "model": resolved_model,
        "messages": _messages(prompt, max_sentences, style),
        "temperature": _temperature(style),
        "max_tokens": 400,
        **({"stream": True} if stream else {}),
    }


def _cloud_generate(provider: str, prompt: str, max_sentences: int, style: str, model: Optional[str] = None) -> Optional[str]:
    base, key, _, headers = _cloud_cfg(provider, model)
    try:
        r = httpx.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}", **headers},
            json=_cloud_body(prompt, max_sentences, style, provider, False, model),
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"].strip() or None
    except Exception:
        return None


def _cloud_stream(provider: str, prompt: str, max_sentences: int, style: str, model: Optional[str] = None) -> Iterator[str]:
    base, key, _, headers = _cloud_cfg(provider, model)
    with httpx.stream(
        "POST",
        f"{base}/chat/completions",
        headers={"Authorization": f"Bearer {key}", **headers},
        json=_cloud_body(prompt, max_sentences, style, provider, True, model),
        timeout=90,
    ) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line or not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                chunk = json.loads(data)
            except json.JSONDecodeError:
                continue
            delta = chunk.get("choices", [{}])[0].get("delta", {}).get("content")
            if delta:
                yield delta


# --- Public API -------------------------------------------------------------

def generate(
    prompt: str,
    max_sentences: int = 5,
    style: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> Optional[str]:
    s = _style(style)
    provider, model = target(provider, model)
    if provider == "ollama":
        return _ollama_generate(prompt, max_sentences, s, model)
    if provider in ("openrouter", "groq"):
        return _cloud_generate(provider, prompt, max_sentences, s, model)
    return None


def generate_stream(
    prompt: str,
    max_sentences: int = 5,
    style: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> Iterator[str]:
    s = _style(style)
    provider, model = target(provider, model)
    try:
        if provider == "ollama":
            yield from _ollama_stream(prompt, max_sentences, s, model)
        elif provider in ("openrouter", "groq"):
            yield from _cloud_stream(provider, prompt, max_sentences, s, model)
    except Exception:
        return
