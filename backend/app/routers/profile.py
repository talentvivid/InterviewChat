from __future__ import annotations

import json

from fastapi import APIRouter

from .. import config
from ..schemas import Profile

router = APIRouter(prefix="/api", tags=["profile"])


def load_profile() -> Profile:
    if config.PROFILE_PATH.exists():
        try:
            return Profile(**json.loads(config.PROFILE_PATH.read_text(encoding="utf-8")))
        except Exception:
            return Profile()
    return Profile()


def save_profile(profile: Profile) -> None:
    config.PROFILE_PATH.write_text(
        json.dumps(profile.model_dump(), indent=2), encoding="utf-8"
    )


@router.get("/profile", response_model=Profile)
def get_profile():
    return load_profile()


@router.put("/profile", response_model=Profile)
def put_profile(profile: Profile):
    save_profile(profile)
    return profile
