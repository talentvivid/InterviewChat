# Interview Coach

A voice + text interview-practice chat. Personalised answers whose **shape
changes with the question type**, built so the logic reads like a human
checklist rather than an AI chatbot.

Nothing here is shared with the TalentVivid project - it is standalone.

## The idea

```
voice/text -> classify intent -> pick answer shape -> slot in profile -> answer
```

- **classifier** (`backend/app/logic/classifier.py`) - a plain ordered list of
  cue checks maps each question to one intent (intro, behavioural, technical,
  coding, situational, salary, motivation, strengths, closing).
- **patterns** (`backend/app/logic/patterns.py`) - each intent owns a fixed
  shape: behavioural -> STAR, technical -> definition/example/trade-off,
  coding -> restate/approach/complexity/edge-cases, and so on.
- **personalize** - your profile facts get slotted into the shape.
- **compose** - renders the shape. The model (Ollama) only ever *rephrases*
  that fixed shape; it never decides what to say.

This keeps answers instant and predictable, and makes the code readable as
ordinary decision logic.

## Engine modes

| Mode     | Behaviour |
|----------|-----------|
| `logic`  | Deterministic template only. No model. Instant, zero AI look. |
| `assist` | Model rephrases the fixed skeleton. Needs Ollama running. |
| `auto`   | `assist` when Ollama is reachable, else `logic`. (default) |

Mode can be set via the header buttons (per message) or `ENGINE_MODE` env var.

## Prerequisites

- Python 3.11+
- Node 18+
- Optional, for `assist` mode: [Ollama](https://ollama.com) then `ollama pull llama3.2:3b`

## Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```

Env (optional): copy `.env.example` to `.env` and set `ENGINE_MODE`,
`OLLAMA_MODEL`, etc.

Endpoints:
- `POST /api/chat` - one-shot answer
- `POST /api/chat/stream` - SSE stream (meta + tokens)
- `GET  /api/classify?message=...` - intent only
- `GET/PUT /api/profile` - stored profile facts
- `GET  /api/models` - curated model catalog grouped by provider (drives the UI picker)
- `GET/POST/PUT/DELETE /api/resume` - attach, read or clear the resume (see below)
- `GET  /api/health` - status + whether Ollama is reachable

## Resume attachment + memory

Attach a resume (`.pdf`, `.docx`, `.txt`, `.md`, `.csv`) from the bar above the
composer. It is parsed to plain text, stored in `backend/data/resume.json`, and
injected into every subsequent answer prompt, so replies are grounded in your
real projects, roles and achievements instead of invented ones. That stored file
is the "memory": attach once and all later questions use it; hit ✕ to remove it.

Parsing: PDFs use `pypdf`, `.docx` is read directly (zip + XML, no extra
dependency), and text files are decoded. You can also paste text directly via
`PUT /api/resume` with `{"text": "..."}`.

Each chat request may override the model for that message with `model` (and/or
`provider`), e.g. `{"message": "...", "model": "openai/gpt-4o-mini"}`. The
catalog lives in `backend/app/model_catalog.py`; add a model there and it shows
up in the picker. Leave `model` unset (the "auto" option) to use the resolved
provider default.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api` to the backend on port 8000.

Voice input uses the browser Web Speech API (Chrome/Edge). "Speak answers"
reads replies aloud.
