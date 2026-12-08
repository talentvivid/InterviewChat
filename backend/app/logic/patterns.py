"""Answer shapes, one per intent.

Each intent maps to a fixed *shape* - the same skeleton a strong candidate
would keep in their head (STAR for behavioural, definition->example->trade-off
for concepts, and so on). Personal details get slotted in; the shape itself
never changes. This is the "pattern changes per question type" behaviour, and
it is pure code.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Section:
    label: str
    text: str


def _join(items: list[str], limit: int = 3) -> str:
    items = [i for i in items if i]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:limit])


def intro_narrative(f: dict, q: str, sig: list[str]) -> list[Section]:
    name = f.get("name") or "your name"
    role = f.get("target_role") or f.get("current_role") or "target role"
    years = f.get("years_experience") or 0
    skills = _join(f.get("skills", []))
    edu = f.get("education") or "education"
    return [
        Section("Present", f"I'm {name}, and I'm focused on the {role} role."),
        Section("Experience", (
            f"I have about {years} year(s) of hands-on experience"
            + (f", most recently at {f['current_company']}" if f.get("current_company") else "")
            + f", and my background is in {edu}."
        )),
        Section("Skills", (
            f"My core strengths are {skills}."
            if skills else "My core strengths are [2-3 skills most relevant to the role]."
        )),
        Section("Fit", (
            f"That maps directly to what {role} needs, and I'd like to bring that here."
        )),
    ]


def star(f: dict, q: str, sig: list[str]) -> list[Section]:
    skills = _join(f.get("skills", []), 2)
    hook = f"using {skills}" if skills else "on the affected area"
    return [
        Section("Situation", "[One line: the project, team and context - keep it brief.]"),
        Section("Task", "[The specific problem or goal you owned, and the constraint.]"),
        Section("Action", (
            f"[2-3 concrete steps you took - emphasise {hook} and decisions you made.]"
        )),
        Section("Result", "[The measurable outcome: number, time saved, quality, or what changed.]"),
        Section("Reflection", "[One sentence on what you learned or would repeat.]"),
    ]


def concept(f: dict, q: str, sig: list[str]) -> list[Section]:
    topic = _topic(q, sig) or "the concept"
    if "difference between" in q.lower() or q.lower().startswith("compare"):
        return [
            Section("Definitions", f"[One line each for: {topic}.]"),
            Section("Key differences", f"[2-3 concrete differences between {topic}.]"),
            Section("When to use", "[Which you'd pick in practice, and why.]"),
        ]
    return [
        Section("Definition", f"{topic} is [a one-sentence, plain-English definition]."),
        Section("How it works", "[2-3 sentences on the mechanism - the 'why it works' part.]"),
        Section("Example", "[A short, concrete example from your work or a common case.]"),
        Section("Trade-off", "[When it's the right tool, and when it isn't - this earns points.]"),
    ]


def code_approach(f: dict, q: str, sig: list[str]) -> list[Section]:
    return [
        Section("Restate", f"[Restate it in your own words: {q.strip()}]"),
        Section("Approach", "[Name the technique, then outline 2-4 ordered steps.]"),
        Section("Complexity", "[State time and space complexity, and why.]"),
        Section("Edge cases", "[Empty input, duplicates, very large input, invalid types, overflow.]"),
        Section("Sketch", "[Write the solution, testing the edge cases as you go.]"),
    ]


def situational(f: dict, q: str, sig: list[str]) -> list[Section]:
    return [
        Section("Understand", "[Restate the scenario and the outcome that matters most.]"),
        Section("Options", "[List 2-3 options with a one-line trade-off each.]"),
        Section("Action", "[Say which you'd pick and do first - interviews reward a decision.]"),
        Section("Outcome", "[Expected result, and how you'd verify or escalate.]"),
    ]


def strengths_weakness(f: dict, q: str, sig: list[str]) -> list[Section]:
    skills = _join(f.get("skills", []), 2)
    return [
        Section("Strength", (
            f"My strongest area is {skills}." if skills
            else "My strongest area is [a skill the role needs]."
        ) + " [Add a 1-line example with a result.]"),
        Section("Weakness", "[A real, non-fatal weakness - brief and honest.]"),
        Section("Mitigation", "[What you actively do about it, and the progress you've made.]"),
    ]


def salary(f: dict, q: str, sig: list[str]) -> list[Section]:
    expected = f.get("expected_salary")
    return [
        Section("Anchor", (
            f"Based on the role and my experience, I'm targeting {expected}."
            if expected else
            "[Give a researched range for the role, city and your experience.]"
        )),
        Section("Context", "[One line tying it to your scope and impact, not just the number.]"),
        Section("Flexibility", (
            f"I'm open to discussing the overall package"
            + (f"; my notice period is {f['notice_period']}" if f.get("notice_period") else "")
            + "."
        )),
    ]


def motivation(f: dict, q: str, sig: list[str]) -> list[Section]:
    role = f.get("target_role") or "this role"
    skills = _join(f.get("skills", []), 2)
    return [
        Section("Reason", "[One specific, true reason tied to the company's product or mission.]"),
        Section("Fit", (
            f"The {role} work lines up with my strengths in {skills}."
            if skills else f"The {role} work lines up with what I do best."
        )),
        Section("Future", "[What you want to grow into here over the next 2-3 years.]"),
    ]


def closing(f: dict, q: str, sig: list[str]) -> list[Section]:
    role = f.get("target_role") or "this role"
    return [
        Section("Ask back", (
            f"- What does success look like in the first 90 days for {role}?\n"
            "- How does the team measure impact day to day?\n"
            "- What's the biggest challenge the team is facing right now?"
        )),
    ]


def clarify(f: dict, q: str, sig: list[str]) -> list[Section]:
    return [
        Section("Clarify", "[Ask one sharp clarifying question so you answer the right thing.]"),
        Section("Answer", "[Give a direct answer, then one supporting example.]"),
    ]


PATTERNS = {
    "intro_narrative": intro_narrative,
    "star": star,
    "concept": concept,
    "code_approach": code_approach,
    "situational": situational,
    "strengths_weakness": strengths_weakness,
    "salary": salary,
    "motivation": motivation,
    "closing": closing,
    "clarify": clarify,
}


def _topic(question: str, signals: list[str]) -> str:
    q = question.strip().rstrip("?").strip()
    low = q.lower()
    for lead in ("what is the difference between", "what's the difference between",
                 "difference between", "compare"):
        if low.startswith(lead):
            return q[len(lead):].strip()
    for lead in ("what is", "what are", "what's", "explain", "define",
                 "how does", "how do", "why is", "when to use"):
        if low.startswith(lead):
            return q[len(lead):].strip()
    return q


def build(pattern: str, facts: dict, question: str, signals: list[str]) -> list[Section]:
    fn = PATTERNS.get(pattern, clarify)
    return fn(facts, question, signals)
