"""Intent classifier, written as a plain ordered decision list.

This is deliberately simple and readable: a person skimming the question would
check "is it a 'tell me about a time' question? a 'what is X' question? a
salary question?" in roughly this order. No embeddings, no model - just the
same checks a human interviewer runs through in their head.

Cue groups carry a weight: distinctive phrases ("tell me about a time",
"expected salary") outweigh generic openers ("what is", "explain"), so a
specific question like "what is your expected salary?" routes to salary, not
to technical.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..schemas import ClassificationResult


@dataclass
class Cue:
    phrases: list[str]
    weight: float = 1.0


@dataclass
class Intent:
    key: str
    label: str
    pattern: str
    cues: list[Cue] = field(default_factory=list)


# Order only breaks exact ties; scoring below is by cue weight.
INTENTS: list[Intent] = [
    Intent("intro", "Introduction / Tell me about yourself", "intro_narrative", cues=[
        Cue(["tell me about yourself", "introduce yourself", "about yourself",
             "walk me through your resume", "walk me through your background",
             "describe yourself"], 3),
        Cue(["background", "profile", "summary"], 1),
    ]),
    Intent("behavioral", "Behavioral (STAR)", "star", cues=[
        Cue(["tell me about a time", "describe a time", "give me an example",
             "have you ever", "a situation where", "when did you"], 3),
        Cue(["conflict", "disagreement", "failure", "mistake", "deadline",
             "pressure", "challenge", "difficult", "teamwork", "led",
             "leadership"], 1),
    ]),
    Intent("situational", "Situational / What would you do", "situational", cues=[
        Cue(["what would you do", "how would you handle", "how would you approach",
             "what if", "imagine you", "suppose", "given a scenario",
             "hypothetically"], 3),
    ]),
    Intent("coding", "Coding / Implementation", "code_approach", cues=[
        Cue(["write a function", "write a program", "implement", "code for",
             "algorithm", "pseudocode", "unit test", "edge case"], 2.5),
        Cue(["reverse", "time complexity", "refactor"], 1.5),
    ]),
    Intent("technical", "Technical / Concept", "concept", cues=[
        Cue(["what is", "what are", "what's", "explain", "difference between",
             "how does", "how do", "define", "why is", "when to use",
             "compare"], 1),
        Cue(["oop", "database", "sql", "api", "rest", "http", "index", "cache",
             "closure", "promise", "heap", "thread", "process", "complexity",
             "join", "normalization"], 1.5),
    ]),
    Intent("strengths_weakness", "Strengths / Weakness", "strengths_weakness", cues=[
        Cue(["strength", "weakness", "greatest weakness",
             "area of improvement", "improve about yourself"], 3),
    ]),
    Intent("salary", "Salary / Compensation", "salary", cues=[
        Cue(["salary", "ctc", "compensation", "package", "expected pay",
             "how much do you expect", "negotiat", "notice period",
             "joining date"], 3),
    ]),
    Intent("motivation", "Motivation / Why us", "motivation", cues=[
        Cue(["why this company", "why should we hire", "why do you want",
             "why us", "where do you see yourself", "5 years", "career goal",
             "why leaving", "why are you leaving"], 2.5),
    ]),
    Intent("closing", "Closing / Your questions", "closing", cues=[
        Cue(["any questions", "do you have questions", "questions for us",
             "anything else", "before we wrap", "any doubt"], 3),
    ]),
]

_GENERAL = Intent("general", "General / Follow-up", "clarify", cues=[])

# Precompile a word-boundary pattern per cue phrase, so short cues like "rest"
# or "led" match whole words only (not inside "interest", "forest", "handled").
# An optional s/es suffix lets singular cues match their plural forms too
# ("strength"/"strengths", "weakness"/"weaknesses", "challenge(s)").
_INFLECT = r"(?:s|es)?"
_CUE_PATTERNS: dict[str, re.Pattern[str]] = {
    phrase: re.compile(r"\b" + re.escape(phrase) + _INFLECT + r"\b")
    for intent in INTENTS
    for cue in intent.cues
    for phrase in cue.phrases
}


def _match(text: str, cues: list[Cue]) -> tuple[float, list[str]]:
    score = 0.0
    matched: list[str] = []
    for cue in cues:
        hit = next((p for p in cue.phrases if _CUE_PATTERNS[p].search(text)), None)
        if hit:
            score += cue.weight
            matched.append(hit)
    return score, matched


def classify(message: str) -> ClassificationResult:
    text = re.sub(r"\s+", " ", message.lower()).strip()

    scored: list[tuple[float, Intent, list[str]]] = []
    for intent in INTENTS:
        score, matched = _match(text, intent.cues)
        if score > 0:
            scored.append((score, intent, matched))

    if not scored:
        return ClassificationResult(
            intent=_GENERAL.key, label=_GENERAL.label,
            confidence=0.3, signals=[],
        )

    scored.sort(key=lambda s: s[0], reverse=True)
    score, intent, matched = scored[0]
    runner_up = scored[1][0] if len(scored) > 1 else 0.0

    # Confidence grows with absolute weight and shrinks when a close rival exists.
    confidence = 0.55 + 0.08 * score - 0.05 * (runner_up / max(score, 1e-6))
    confidence = max(0.3, min(confidence, 0.98))

    return ClassificationResult(
        intent=intent.key, label=intent.label,
        confidence=round(confidence, 2), signals=matched,
    )
