import time
from datetime import datetime, timezone
import threading

import numpy as np

import cv2
from ultralytics import YOLO

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager

from pathlib import Path

KNOWN_CAMERAS = {"cam-1", "cam-2", "cam-3", "cam-4"}
models = {cam: YOLO("yolo26n.pt") for cam in KNOWN_CAMERAS} 
locks = {cam: threading.Lock() for cam in KNOWN_CAMERAS}

TRACKER = Path(__file__).parent / "trackers" / "bytetrack_match09.yaml" # / joins paths

@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── runs ONCE at startup, before the first request is accepted ──
    frame_zero = np.zeros((640, 360, 3), dtype=np.uint8)   # height 640, width 360, 3 colour channels, all 0 = black
    t0 = time.perf_counter()
    print("Warming Models Up ......")
    for model in models.values():
        model.predict(frame_zero, verbose = False) 
    elapsed_ms = (time.perf_counter() - t0) * 1000
    print(f"Pre-load elapsed : {elapsed_ms:.0f} ms")
    yield
    # ── runs ONCE at shutdown (Ctrl+C) ──
    print("Shutting down")

app = FastAPI(title="CCTS Backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # exactly the frontend's origin
    allow_methods=["*"],
    allow_headers=["*"],
)

class Vehicle(BaseModel):
    track_id: int
    label: str
    confidence: float
    box: list[int]

class DetectResponse(BaseModel):
    camera_id: str
    filename: str | None
    content_type: str | None
    size_bytes: int
    received_at: datetime
    vehicles: list[Vehicle]
    image_width: int
    image_height: int

@app.get("/api/health")  # decorator: "call this function for GET /api/health"
def health() -> dict[str, str]:
    return {"status": "ok"}  # FastAPI converts the return value to JSON


@app.post("/api/detect")
def detect(camera_id: str = Form(), frame: UploadFile = File()) -> DetectResponse:
    if camera_id not in KNOWN_CAMERAS:
        raise HTTPException(status_code=404, detail=f"Unknown camera: {camera_id}")

    data = frame.file.read()
    if not len(data):
        raise HTTPException(status_code=400, detail="Empty upload")

    arr = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(arr, cv2.IMREAD_COLOR) 

    if image is None:
        raise HTTPException(status_code=400, detail="Could not decode the image")

    size = len(data)
    date = datetime.now(timezone.utc)

    with locks[camera_id]:
        model = models[camera_id]    
        results = model.track(image, imgsz=960, persist=True, verbose=False, classes=[2, 3, 5, 7], tracker=str(TRACKER))
 
    r = results[0]

    vehicles = []


    if r.boxes.id is not None:
        for track_id, cls, confidence, box in zip(r.boxes.id.int().tolist(),
                                                    r.boxes.cls.tolist(), 
                                                    r.boxes.conf.tolist(),
                                                    r.boxes.xyxy.int().tolist()):
            label = model.names[int(cls)]
            vehicles.append(Vehicle(track_id=track_id,
                                    label=label,
                                    confidence=round(confidence,2),
                                    box=box))
    
    return DetectResponse(
        camera_id=camera_id,
        filename=frame.filename,
        content_type=frame.content_type,
        size_bytes=size,
        received_at=date,
        vehicles= vehicles,
        image_width=image.shape[1],
        image_height=image.shape[0],
    )

@app.post("/api/cameras/{camera_id}/reset")
def reset_camera(camera_id: str) -> dict[str, str]:
    if camera_id not in KNOWN_CAMERAS:
        raise HTTPException(status_code=404, detail=f"Unknown camera: {camera_id}")

    with locks[camera_id]:
        model = models[camera_id]
        predictor = getattr(model, "predictor", None)
        if predictor is not None:
            for tracker in getattr(predictor, "trackers", []):
                tracker.reset()
    
    return {"status": "reset", "camera_id": camera_id}