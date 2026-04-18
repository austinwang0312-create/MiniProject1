import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

PROCESSING_FN_URL = os.environ["PROCESSING_FN_URL"].rstrip("/")

app = FastAPI(title="Submission Event Function")


class EventPayload(BaseModel):
    submission_id: str


@app.post("/")
async def handle_event(body: EventPayload) -> dict:
    """Turn a new submission event into a processing request."""
    processing_request = {"submission_id": body.submission_id}
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(f"{PROCESSING_FN_URL}/", json=processing_request)
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=r.text)
    return {"ok": True, "forwarded": processing_request}
