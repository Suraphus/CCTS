from datetime import datetime, timezone
import threading

import numpy as np

import cv2
from ultralytics import YOLO

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="CCTS Backend")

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

KNOWN_CAMERAS = {"cam-1", "cam-2", "cam-3", "cam-4"}
models = {cam: YOLO("yolo26n.pt") for cam in KNOWN_CAMERAS} 
locks = {cam: threading.Lock() for cam in KNOWN_CAMERAS}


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
        results = model.track(image, persist=True, verbose=False, classes=[2, 3, 5, 7], tracker="bytetrack.yaml")
 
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
    )
