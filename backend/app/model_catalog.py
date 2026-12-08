"""Curated catalog of models that write natural, human-sounding answers.

This powers the /api/models endpoint so the frontend can offer a model picker.
Adding a model here is all it takes for it to show up in the UI. The models are
grouped by provider; a provider is only usable when it is configured (Ollama
running, or an API key set).
"""
from __future__ import annotations

from . import config

# id -> shown in the picker label. Order is the order shown in the UI.
CATALOG: dict[str, list[dict]] = {
    "ollama": [
        {"id": "llama3.1:8b", "label": "Llama 3.1 8B"},
        {"id": "llama3.2:3b", "label": "Llama 3.2 3B"},
        {"id": "qwen2.5:7b-instruct", "label": "Qwen2.5 7B Instruct"},
        {"id": "mistral-nemo:12b", "label": "Mistral Nemo 12B"},
        {"id": "gemma2:9b", "label": "Gemma 2 9B"},
    ],
    "openrouter": [
        {"id": "deepseek/deepseek-v4.1-flash", "label": "DeepSeek V4.1 Flash"},
        {"id": "deepseek/deepseek-v4.1-flash-1017", "label": "DeepSeek V4.1 Flash 1017"},
        {"id": "anthropic/claude-3.5-sonnet", "label": "Claude 3.5 Sonnet"},
        {"id": "openai/gpt-4o-mini", "label": "GPT-4o mini"},
        {"id": "google/gemini-flash-1.5", "label": "Gemini Flash 1.5"},
        {"id": "meta-llama/llama-3.1-70b-instruct", "label": "Llama 3.1 70B"},
        {"id": "deepseek/deepseek-chat", "label": "DeepSeek Chat"},
    ],
    "groq": [
        {"id": "llama-3.3-70b-versatile", "label": "Llama 3.3 70B Versatile"},
        {"id": "llama-3.1-8b-instant", "label": "Llama 3.1 8B Instant"},
        {"id": "mixtral-8x7b-32768", "label": "Mixtral 8x7B"},
    ],
}

PROVIDER_LABELS = {
    "ollama": "Ollama (local)",
    "openrouter": "OpenRouter",
    "groq": "Groq",
}

# The model each provider falls back to when the request does not name one.
PROVIDER_DEFAULT = {
    "ollama": config.OLLAMA_MODEL,
    "openrouter": config.OPENROUTER_MODEL,
    "groq": config.GROQ_MODEL,
}


def provider_of(model_id: str) -> str | None:
    """Return the provider that owns a catalog model id, else None."""
    for provider, items in CATALOG.items():
        if any(m["id"] == model_id for m in items):
            return provider
    return None


def default_model(provider: str) -> str:
    return PROVIDER_DEFAULT.get(provider, "")
