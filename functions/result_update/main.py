import os

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_SERVICE_URL = os.environ["DATA_SERVICE_URL"].rstrip("/")

app = FastAPI(title="Result Update Function")


class ResultPayload(BaseModel):
    submission_id: str
    status: str
    note: str


@app.post("/")
async def apply_result(body: ResultPayload) -> dict:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.patch(
            f"{DATA_SERVICE_URL}/submissions/{body.submission_id}",
            json={"status": body.status, "note": body.note},
        )
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=r.text)
    return r.json()
