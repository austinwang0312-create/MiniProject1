import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_SERVICE_URL = os.environ["DATA_SERVICE_URL"].rstrip("/")
SUBMISSION_EVENT_FN_URL = os.environ["SUBMISSION_EVENT_FN_URL"].rstrip("/")

app = FastAPI(title="Workflow Service")


class SubmitBody(BaseModel):
    title: str | None = None
    description: str | None = None
    poster_filename: str | None = None


@app.post("/api/submit")
async def submit(body: SubmitBody) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(
            f"{DATA_SERVICE_URL}/submissions",
            json={
                "title": body.title,
                "description": body.description,
                "poster_filename": body.poster_filename,
            },
        )
        if r.status_code >= 400:
            raise HTTPException(status_code=502, detail=f"data service: {r.text}")
        record = r.json()
        submission_id = record["id"]

        ev = await client.post(
            f"{SUBMISSION_EVENT_FN_URL}/",
            json={"submission_id": submission_id},
        )
        if ev.status_code >= 400:
            raise HTTPException(
                status_code=502,
                detail=f"submission event function: {ev.text}",
            )

    return {"submission_id": submission_id, "status": record.get("status")}
