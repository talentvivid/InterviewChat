"""The pipeline: classify -> shape -> personalize -> compose.

All the "thinking" happens in plain code. The model, when used, only rewrites
the skeleton the pipeline already decided on.
"""
from __future__ import annotations

from typing import Iterator, Optional

from .. import config, llm, model_catalog, resume
from ..schemas import ClassificationResult, Profile
from . import classifier, compose, patterns, personalize


def _resolve_mode(
    requested: Optional[str],
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> str:
    mode = (requested or config.ENGINE_MODE).lower()
    if mode in ("logic", "assist"):
        return mode
    # auto
    resolved_provider, _ = llm.target(provider, model)
    return "assist" if llm.is_available(provider=resolved_provider) else "logic"


def _resolve_target(provider: Optional[str], model: Optional[str]) -> tuple[str, str]:
    """Effective (provider, model) for a request, with the model defaulted."""
    resolved_provider, resolved_model = llm.target(provider, model)
    return resolved_provider, resolved_model or model_catalog.default_model(resolved_provider)


def answer(
    message: str,
    profile: Optional[Profile],
    mode: Optional[str] = None,
    style: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
):
    classification = classifier.classify(message)
    facts = personalize.build_facts(profile)
    pattern_key = _pattern_key(classification)
    sections = patterns.build(pattern_key, facts, message, classification.signals)

    resolved = _resolve_mode(mode, provider, model)
    provider_used, model_used = _resolve_target(provider, model)
    logic_text = compose.render_logic(message, sections)

    if resolved == "assist":
        written = llm.generate(
            compose.render_prompt(message, sections, facts, resume.context()),
            style=style,
            provider=provider,
            model=model,
        )
        if written:
            return written, classification, pattern_key, "assist", provider_used, model_used
        resolved = "logic"
    return logic_text, classification, pattern_key, resolved, provider_used, model_used


def _pattern_key(classification: ClassificationResult) -> str:
    for intent in classifier.INTENTS:
        if intent.key == classification.intent:
            return intent.pattern
    return "clarify"


def stream(
    message: str,
    profile: Optional[Profile],
    mode: Optional[str] = None,
    style: Optional[str] = None,
    provider: Optional[str] = None,
    model: Optional[str] = None,
) -> Iterator[dict]:
    classification = classifier.classify(message)
    facts = personalize.build_facts(profile)
    pattern_key = _pattern_key(classification)
    sections = patterns.build(pattern_key, facts, message, classification.signals)

    resolved = _resolve_mode(mode, provider, model)
    provider_used, model_used = _resolve_target(provider, model)

    meta = {
        "type": "meta",
        "intent": classification.intent,
        "intent_label": classification.label,
        "confidence": classification.confidence,
        "signals": classification.signals,
        "pattern": pattern_key,
        "mode_used": resolved,
        "style": style or config.ANSWER_STYLE,
        "provider": provider_used,
        "model": model_used,
    }
    yield meta

    if resolved == "assist":
        produced = False
        for token in llm.generate_stream(
            compose.render_prompt(message, sections, facts, resume.context()),
            style=style,
            provider=provider,
            model=model,
        ):
            produced = True
            yield {"type": "token", "text": token}
        if produced:
            yield {"type": "done"}
            return
        # Model produced nothing -> fall back to deterministic text, and correct
        # the badge so it does not keep claiming "assist".
        resolved = "logic"
        yield {**meta, "mode_used": "logic"}

    logic_text = compose.render_logic(message, sections)
    for word in logic_text.split(" "):
        yield {"type": "token", "text": word + " "}
    yield {"type": "done"}
