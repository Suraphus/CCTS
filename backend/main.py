from datetime import datetime, timezone

from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="CCTS Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # exactly the frontend's origin
    allow_methods=["*"],
    allow_headers=["*"],
)


class DetectResponse(BaseModel):
    camera_id: str
    filename: str | None
    content_type: str | None
    size_bytes: int
    received_at: datetime


@app.get("/api/health")  # decorator: "call this function for GET /api/health"
def health() -> dict[str, str]:
    return {"status": "ok"}  # FastAPI converts the return value to JSON


@app.post("/api/detect")
async def detect(camera_id: str = Form(), frame: UploadFile = File()) -> DetectResponse:
    data = await frame.read()
    size = len(data)
    date = datetime.now(timezone.utc).isoformat()
    return DetectResponse(
        camera_id=camera_id,
        filename=frame.filename,
        content_type=frame.content_type,
        size_bytes=size,
        received_at=date,
    )
