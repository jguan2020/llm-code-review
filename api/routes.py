from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from storage import SubmissionRecord, SubmissionStore


router = APIRouter()

_store = SubmissionStore()


class CodeSubmission(BaseModel):
    language: str
    code: str


@router.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/codesubmit")
async def submit_code(submission: CodeSubmission) -> dict[str, str | int | bool]:
    record = SubmissionRecord(language=submission.language, code=submission.code)
    _store.save(record)
    # Echo back basic info for now
    return {
        "language": submission.language,
        "code": submission.code,
        "received": True,
    }


@router.get("/codesubmit")
async def retrieve_code() -> dict[str, str]:
    current = _store.get_latest()
    if current is None:
        raise HTTPException(status_code=404, detail="No submission stored")

    return {
        "code": current.code,
    }
