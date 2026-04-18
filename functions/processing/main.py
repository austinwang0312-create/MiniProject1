import os
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_SERVICE_URL = os.environ["DATA_SERVICE_URL"].rstrip("/")
RESULT_UPDATE_FN_URL = os.environ["RESULT_UPDATE_FN_URL"].rstrip("/")

app = FastAPI(title="Processing Function")


class ProcessingRequest(BaseModel):
    submission_id: str


def _present(value: str | None) -> bool:
    return value is not None and str(value).strip() != ""


def evaluate_submission(
    title: str | None, description: str | None, poster_filename: str | None
) -> tuple[Literal["READY", "NEEDS REVISION", "INCOMPLETE"], str]:
    if not _present(title) or not _present(description) or not _present(poster_filename):
        return (
            "INCOMPLETE",
            "One or more required fields (title, description, poster filename) are missing.",
        )

    desc = str(description).strip()
    name = str(poster_filename).strip()
    lower = name.lower()
    valid_ext = lower.endswith(".jpg") or lower.endswith(".jpeg") or lower.endswith(".png")

    if len(desc) < 30 or not valid_ext:
        parts: list[str] = []
        if len(desc) < 30:
            parts.append("the description must be at least 30 characters")
        if not valid_ext:
            parts.append(
                "the poster filename must end with .jpg, .jpeg, or .png (case-insensitive)"
            )
        return ("NEEDS REVISION", "Please revise: " + "; and ".join(parts) + ".")

    return (
        "READY",
        "All checks passed: required fields present, description length OK, and filename extension is valid.",
    )


@app.post("/")
async def process(body: ProcessingRequest) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(f"{DATA_SERVICE_URL}/submissions/{body.submission_id}")
        if r.status_code == 404:
            raise HTTPException(status_code=404, detail="submission not found")
        if r.status_code >= 400:
            raise HTTPException(status_code=502, detail=r.text)
        rec = r.json()

        status, note = evaluate_submission(
            rec.get("title"), rec.get("description"), rec.get("poster_filename")
        )

        ur = await client.post(
            f"{RESULT_UPDATE_FN_URL}/",
            json={"submission_id": body.submission_id, "status": status, "note": note},
        )
        if ur.status_code >= 400:
            raise HTTPException(status_code=502, detail=ur.text)

    return {"submission_id": body.submission_id, "status": status, "note": note}
