import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
PROFILE_PATH = DATA_DIR / "profile.json"
RESUME_PATH = DATA_DIR / "resume.json"
ENV_PATH = BASE_DIR / ".env"


def _load_env_file(path: Path) -> None:
    """Tiny .env loader - no external dependency. Existing env vars win."""
    if not path.exists():
        return
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except Exception:
        return
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(ENV_PATH)

# Ollama (open-source, local) settings.
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

# How long (seconds) an Ollama availability probe result is cached.
OLLAMA_PROBE_TTL = float(os.getenv("OLLAMA_PROBE_TTL", "15"))

# Which model backend to use: ollama | openrouter | groq | auto.
#   auto -> Ollama if reachable, else OpenRouter/Groq if a key is set, else none.
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "auto").lower()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-chat")
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")

# Engine mode:
#   "logic"  -> deterministic templates only (no model call, instant, no AI look)
#   "assist" -> model writes the answer following the chosen shape
#   "auto"   -> use "assist" when a model backend is reachable, else "logic"
ENGINE_MODE = os.getenv("ENGINE_MODE", "auto").lower()

# Answer voice: human | crisp | formal  (see app/prompts.py)
ANSWER_STYLE = os.getenv("ANSWER_STYLE", "human").lower()

# Frontend dev origin allowed to call the API.
CORS_ORIGINS = [
    o.strip()
    for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if o.strip()
]

DATA_DIR.mkdir(parents=True, exist_ok=True)
