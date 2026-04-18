import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime

from fastapi import FastAPI, HTTPException
from typing import Literal

from pydantic import BaseModel

DB_PATH = os.environ.get("DATABASE_PATH", "/data/submissions.db")

app = FastAPI(title="Data Service")


def init_db() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS submissions (
                id TEXT PRIMARY KEY,
                title TEXT,
                description TEXT,
                poster_filename TEXT,
                status TEXT NOT NULL,
                note TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


class SubmissionCreate(BaseModel):
    title: str | None = None
    description: str | None = None
    poster_filename: str | None = None


class SubmissionRecord(BaseModel):
    id: str
    title: str | None
    description: str | None
    poster_filename: str | None
    status: str
    note: str | None = None
    created_at: str
    updated_at: str


class SubmissionUpdate(BaseModel):
    status: Literal["READY", "NEEDS REVISION", "INCOMPLETE"]
    note: str


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post("/submissions", response_model=SubmissionRecord)
def create_submission(body: SubmissionCreate) -> SubmissionRecord:
    sid = str(uuid.uuid4())
    now = datetime.utcnow().isoformat() + "Z"
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO submissions (id, title, description, poster_filename, status, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sid,
                body.title,
                body.description,
                body.poster_filename,
                "PENDING",
                None,
                now,
                now,
            ),
        )
        conn.commit()
    return get_submission(sid)


@app.get("/submissions/{submission_id}", response_model=SubmissionRecord)
def get_submission(submission_id: str) -> SubmissionRecord:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM submissions WHERE id = ?", (submission_id,)
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="not found")
    return SubmissionRecord(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        poster_filename=row["poster_filename"],
        status=row["status"],
        note=row["note"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


@app.patch("/submissions/{submission_id}", response_model=SubmissionRecord)
def update_submission(submission_id: str, body: SubmissionUpdate) -> SubmissionRecord:
    now = datetime.utcnow().isoformat() + "Z"
    with get_conn() as conn:
        cur = conn.execute(
            """
            UPDATE submissions
            SET status = ?, note = ?, updated_at = ?
            WHERE id = ?
            """,
            (body.status, body.note, now, submission_id),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="not found")
    return get_submission(submission_id)
