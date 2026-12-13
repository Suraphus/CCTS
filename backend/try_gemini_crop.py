import time

import cv2
from ultralytics import YOLO

from typing import Literal
from pydantic import BaseModel, Field

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()

GEMINI_MODEL = "gemini-3.5-flash-lite"

class VehicleInfo(BaseModel):
    color: str = Field(description="Main body colour in one or two simple words, e.g. 'white', 'dark grey'")
    vehicle_type: Literal["sedan", "hatchback", "suv", "pickup", "van", "bus", "truck", "motorcycle", "other"]
    plate: str | None = Field(description="Licence plate text exactly as visible, or null if not readable and cant see fully dont guess any character")

model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")

ok, frame = cap.read()
if not ok:
    raise FileNotFoundError("Could not read a frame from the video")

results = model.predict(frame, imgsz=960, verbose=False, classes=[2,3,5,7])

r = results[0]

boxes = r.boxes.xyxy.int().tolist()
if not boxes:
    raise SystemExit("No vehicles found in this frame")
biggest = boxes[0]
max_area = 0

for box in boxes:
    width = box[2] - box[0]
    height = box[3] - box[1]

    if width * height > max_area:
        biggest = box
        max_area = width * height

x1, y1, x2, y2 = biggest
crop = frame[y1:y2, x1:x2]

if not cv2.imwrite("crop.jpg", crop):
    raise SystemExit("Cannot save .jpg")

ok, jpg = cv2.imencode(".jpg", crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
if not ok: 
    raise ValueError("imencode failed")

t0 = time.perf_counter()
resp = client.models.generate_content(
    model=GEMINI_MODEL,
    contents=[types.Part.from_bytes(data=jpg.tobytes(), mime_type="image/jpeg"),
              "Describe the vehicle in this traffic-camera crop."],
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=VehicleInfo,
        temperature=0,
    ),
)
elapsed_ms = (time.perf_counter() - t0) * 1000

print(f"Total time call: {elapsed_ms} ms")
print(resp.text)
print(resp.parsed)
print(type(resp.parsed))