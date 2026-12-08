from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import config
from .routers import chat, profile, resume

app = FastAPI(title="Interview Chat - Human-Logic Engine", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(profile.router)
app.include_router(resume.router)


@app.get("/api/health")
def health():
    from . import llm

    from . import prompts

    provider = llm.resolve_provider()
    return {
        "status": "ok",
        "engine_mode": config.ENGINE_MODE,
        "answer_style": config.ANSWER_STYLE,
        "styles": list(prompts.STYLE_GUIDES.keys()),
        "llm_provider": provider,
        "llm_available": llm.is_available(force=True),
        "ollama_model": config.OLLAMA_MODEL,
        "openrouter_model": config.OPENROUTER_MODEL,
        "groq_model": config.GROQ_MODEL,
    }


@app.get("/api/models")
def list_models():
    from . import llm, model_catalog

    active_provider, active_model = llm.target()
    providers = [
        {
            "provider": provider,
            "label": model_catalog.PROVIDER_LABELS.get(provider, provider),
            "available": llm.is_available(provider=provider),
            "default_model": model_catalog.default_model(provider),
            "models": [dict(m) for m in items],
        }
        for provider, items in model_catalog.CATALOG.items()
    ]
    return {
        "default": "auto",
        "active_provider": active_provider,
        "active_model": active_model or model_catalog.default_model(active_provider),
        "providers": providers,
    }
