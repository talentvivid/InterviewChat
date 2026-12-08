from typing import Optional
from pydantic import BaseModel, Field


class Profile(BaseModel):
    name: str = ""
    target_role: str = ""
    years_experience: float = 0
    education: str = ""
    skills: list[str] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    current_company: str = ""
    notice_period: str = ""
    expected_salary: str = ""


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    mode: Optional[str] = None  # overrides ENGINE_MODE for this request
    style: Optional[str] = None  # overrides ANSWER_STYLE: human | crisp | formal
    model: Optional[str] = None  # overrides the model id (see /api/models)
    provider: Optional[str] = None  # overrides the provider: ollama | openrouter | groq
    profile: Optional[Profile] = None  # overrides stored profile for this request


class ResumeInfo(BaseModel):
    filename: str = ""
    chars: int = 0
    uploaded_at: str = ""
    preview: str = ""


class ResumeText(BaseModel):
    text: str
    filename: Optional[str] = None


class ClassificationResult(BaseModel):
    intent: str
    label: str
    confidence: float
    signals: list[str] = Field(default_factory=list)


class ChatResponse(BaseModel):
    reply: str
    session_id: str
    intent: str
    intent_label: str
    confidence: float
    pattern: str
    mode_used: str
    provider_used: str = "none"
    model_used: str = ""
