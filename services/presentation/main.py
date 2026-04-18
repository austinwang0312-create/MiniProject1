import os

import httpx
from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

WORKFLOW_SERVICE_URL = os.environ["WORKFLOW_SERVICE_URL"].rstrip("/")
DATA_SERVICE_URL = os.environ["DATA_SERVICE_URL"].rstrip("/")

app = FastAPI(title="Presentation Service")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("home.html", {"request": request})


@app.post("/submit")
async def submit(
    request: Request,
    title: str | None = Form(None),
    description: str | None = Form(None),
    poster_filename: str | None = Form(None),
):
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            f"{WORKFLOW_SERVICE_URL}/api/submit",
            json={
                "title": title,
                "description": description,
                "poster_filename": poster_filename,
            },
        )
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=r.text)
    data = r.json()
    return RedirectResponse(
        url=f"/submission/{data['submission_id']}", status_code=303
    )


@app.get("/submission/{submission_id}", response_class=HTMLResponse)
async def submission(request: Request, submission_id: str) -> HTMLResponse:
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(f"{DATA_SERVICE_URL}/submissions/{submission_id}")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail="not found")
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=r.text)
    rec = r.json()
    return templates.TemplateResponse(
        "submission.html",
        {"request": request, "rec": rec},
    )
