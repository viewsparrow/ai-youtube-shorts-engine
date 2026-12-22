"""Starter API for the AI YouTube Shorts project.

This first free-tier prototype provides a health check and a job queue API.
It deliberately does not download arbitrary YouTube videos. To process a video,
provide media that you own or are authorized to use through a future upload flow.
"""

import os
import secrets
import time
from typing import Any

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="AI YouTube Shorts Engine",
    version="0.1.0",
    description="Starter processing API for the Google Apps Script Shorts dashboard.",
)

API_TOKEN = os.getenv("API_TOKEN", "")
JOBS: dict[str, dict[str, Any]] = {}


class RequestedOutput(BaseModel):
    aspectRatio: str = "9:16"
    subtitles: bool = True
    selectAllGoodMoments: bool = True


class JobRequest(BaseModel):
    videoId: str = Field(min_length=3, max_length=100)
    title: str = "Untitled video"
    channel: str = ""
    durationSeconds: int | None = None
    videoUrl: str = ""
    requestedOutput: RequestedOutput = Field(default_factory=RequestedOutput)


def check_token(authorization: str | None) -> None:
    # Set API_TOKEN in Render environment variables and send it as a Bearer token.
    if not API_TOKEN:
        raise HTTPException(status_code=503, detail="Server API_TOKEN is not configured.")
    expected = f"Bearer {API_TOKEN}"
    if not authorization or not secrets.compare_digest(authorization, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API token.")


@app.get("/")
def root():
    return {"service": "AI YouTube Shorts Engine", "status": "online", "version": app.version}


@app.get("/health")
def health():
    return {"ok": True, "service": "ai-youtube-shorts-engine", "version": app.version}


@app.post("/jobs")
def create_job(payload: JobRequest, authorization: str | None = Header(default=None)):
    check_token(authorization)
    # This is a queue-only starter. No media is fetched or rendered at this stage.
    job_id = secrets.token_urlsafe(12)
    JOBS[job_id] = {
        "jobId": job_id,
        "status": "WAITING_FOR_MEDIA",
        "progress": 0,
        "message": (
            "Job received. Media processing is not enabled yet; the next version "
            "will accept an authorized video upload."
        ),
        "createdAt": int(time.time()),
        "video": payload.model_dump(),
        "clips": [],
    }
    return {"jobId": job_id, "status": "WAITING_FOR_MEDIA", "message": JOBS[job_id]["message"]}


@app.get("/jobs/{job_id}")
def get_job(job_id: str, authorization: str | None = Header(default=None)):
    check_token(authorization)
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found. Free prototype jobs are temporary.")
    return job
