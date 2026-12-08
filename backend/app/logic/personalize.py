"""Turn a raw profile into the small set of facts the patterns slot in."""
from __future__ import annotations

from ..schemas import Profile


def build_facts(profile: Profile | None) -> dict:
    if profile is None:
        profile = Profile()

    skills = [s.strip() for s in profile.skills if s and s.strip()]
    return {
        "name": profile.name.strip(),
        "target_role": profile.target_role.strip(),
        "current_role": profile.target_role.strip(),
        "years_experience": profile.years_experience,
        "education": profile.education.strip(),
        "skills": skills,
        "primary_skill": skills[0] if skills else "",
        "achievements": [a for a in profile.achievements if a],
        "projects": [p for p in profile.projects if p],
        "current_company": profile.current_company.strip(),
        "notice_period": profile.notice_period.strip(),
        "expected_salary": profile.expected_salary.strip(),
    }
