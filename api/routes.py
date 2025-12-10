from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel


router = APIRouter()

_current_submission: Optional["CodeSubmission"] = None


class CodeSubmission(BaseModel):
    language: str
    code: str


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/codesubmit")
async def submit_code(submission: CodeSubmission) -> dict[str, str | int | bool]:
    global _current_submission
    _current_submission = submission
    # Echo back basic info for now
    return {
        "language": submission.language,
        "code": submission.code,
        "received": True,
    }


@router.get("/codesubmit")
async def retrieve_code() -> dict[str, str]:
    if _current_submission is None:
        raise HTTPException(status_code=404, detail="No submission stored")

    return {
        "code": _current_submission.code,
    }
