from datetime import datetime, timezone

from fastapi import FastAPI, File, Form, UploadFile
from pydantic import BaseModel

app = FastAPI(title="CCTS Backend")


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
