"""
FastAPI server — serves the frontend and handles video generation.
"""
import os
import sys
import asyncio
from pathlib import Path

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from services.pipeline import VideoPipeline

# ── App ────────────────────────────────────────
app = FastAPI(title="AI Reel Generator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve outputs
app.mount("/outputs", StaticFiles(directory=Config.OUTPUT_DIR), name="outputs")

# ── State ──────────────────────────────────────
jobs: dict = {}
pipeline = VideoPipeline()


# ── Models ─────────────────────────────────────
class VideoRequest(BaseModel):
    concept: str
    style: str = "cartoon"
    duration: str = "short"      # short | medium | long
    language: str = "hindi"      # hindi | english
    voice_style: str = "dramatic"


class JobResponse(BaseModel):
    job_id: str
    status: str
    progress: int = 0
    message: str = ""
    video_url: Optional[str] = None
    error: Optional[str] = None


# ── Routes ─────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    frontend_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if frontend_path.exists():
        return HTMLResponse(frontend_path.read_text(encoding="utf-8"))
    return HTMLResponse("<h1>Frontend not found</h1>")


@app.post("/api/generate", response_model=JobResponse)
async def generate_video(req: VideoRequest, bg: BackgroundTasks):
    import uuid
    job_id = uuid.uuid4().hex[:12]
    jobs[job_id] = {
        "status": "queued",
        "progress": 0,
        "message": "In queue...",
        "video_url": None,
        "error": None,
    }
    bg.add_task(run_pipeline, job_id, req)
    return JobResponse(job_id=job_id, status="queued", progress=0,
                       message="Job queued!")


@app.get("/api/status/{job_id}", response_model=JobResponse)
async def get_status(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    return JobResponse(job_id=job_id, **jobs[job_id])


@app.get("/api/download/{job_id}")
async def download(job_id: str):
    if job_id not in jobs:
        raise HTTPException(404, "Job not found")
    job = jobs[job_id]
    if job["status"] != "completed" or not job["video_url"]:
        raise HTTPException(400, "Video not ready")

    file_path = job["video_url"]
    if not os.path.exists(file_path):
        raise HTTPException(404, "File not found")
    return FileResponse(file_path, media_type="video/mp4",
                        filename=os.path.basename(file_path))


@app.get("/api/health")
async def health():
    return {"status": "ok", "jobs_count": len(jobs)}


# ── Background Task ───────────────────────────
async def run_pipeline(job_id: str, req: VideoRequest):
    def progress_cb(pct, msg):
        jobs[job_id]["progress"] = pct
        jobs[job_id]["message"] = msg
        jobs[job_id]["status"] = "processing"

    try:
        video_path = await pipeline.generate(
            concept=req.concept,
            style=req.style,
            duration=req.duration,
            language=req.language,
            voice_style=req.voice_style,
            job_id=job_id,
            progress_callback=progress_cb,
        )
        jobs[job_id].update({
            "status": "completed",
            "progress": 100,
            "message": "🎉 Video ready!",
            "video_url": video_path,
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        jobs[job_id].update({
            "status": "error",
            "progress": 0,
            "message": "Failed",
            "error": str(e),
        })


# ── Run ────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)