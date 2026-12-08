"""Compose the final answer from the chosen shape.

Two renderers:
  - render_logic: the labeled skeleton itself (works with zero model)
  - render_prompt: the skeleton handed to the model for rephrasing only
"""
from __future__ import annotations

from .patterns import Section


def render_logic(question: str, sections: list[Section]) -> str:
    lines = [f"{s.label}: {s.text}" for s in sections]
    return "\n\n".join(lines)


def render_prompt(
    question: str,
    sections: list[Section],
    facts: dict | None = None,
    resume_text: str = "",
) -> str:
    body = "\n".join(f"- {s.label}: {s.text}" for s in sections)
    profile_block = ""
    if facts:
        known = {k: v for k, v in facts.items() if v}
        profile_block = f"Candidate profile: {known}\n\n"
    resume_block = ""
    if resume_text:
        resume_block = (
            "Candidate resume (the candidate's real projects, roles, skills and "
            "achievements). Ground every concrete example, project name, metric "
            "and outcome in this resume and prefer it over inventing anything; "
            "only invent when the resume is silent on the point:\n"
            f"{resume_text}\n\n"
        )
    return (
        f"{profile_block}"
        f"{resume_block}"
        f"Interview question: {question}\n\n"
        "Required answer shape (follow these sections, in this order):\n"
        f"{body}\n"
    )
