from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, File, HTTPException, UploadFile

from .. import resume
from ..resume import MAX_UPLOAD_BYTES
from ..schemas import ResumeInfo, ResumeText

router = APIRouter(prefix="/api", tags=["resume"])


@router.get("/resume", response_model=Optional[ResumeInfo])
def get_resume():
    return resume.info()


@router.post("/resume", response_model=ResumeInfo)
async def upload_resume(file: UploadFile = File(...)):
    chunks: list[bytes] = []
    total = 0
    while True:
        chunk = await file.read(1024 * 1024)
        if not chunk:
            break
        total += len(chunk)
        if total > MAX_UPLOAD_BYTES:
            raise HTTPException(
                status_code=413,
                detail=f"File too large. Max {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
            )
        chunks.append(chunk)

    data = b"".join(chunks)
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")
    try:
        text = resume.extract_text(file.filename or "resume", data)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    resume.save(file.filename or "resume", text)
    return resume.info()


@router.put("/resume", response_model=ResumeInfo)
def put_resume_text(payload: ResumeText):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="No text provided.")
    resume.save(payload.filename or "pasted-resume.txt", text)
    return resume.info()


@router.delete("/resume")
def delete_resume():
    resume.clear()
    return {"ok": True}
