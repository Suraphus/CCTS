import time
import sys
import cv2


import httpx

MAX_SIDE = 640

camera_id = sys.argv[1]
STEP = int(sys.argv[2])
frame_index = 0
frame_sent = 0
total_ms = 0
total_vehicles = 0
unique_ids = set()

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")

with httpx.Client(base_url="http://127.0.0.1:8000") as client:
    res = client.post(f"/api/cameras/{camera_id}/reset")
    res.raise_for_status()
    while True:
        ok, frame = cap.read()

        if not ok:
            break

        if frame_index % STEP != 0:
            frame_index+=1
            continue

        frame_sent += 1

        h,w = frame.shape[:2]
        scale = min(1, MAX_SIDE/max(h,w))

        new_h = round(h*scale)
        new_w = round(w*scale)

        frame = cv2.resize(frame, (new_w, new_h))


        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ok:
            raise ValueError("imencode failed")

        jpg_bytes = buf.tobytes()

        data = {"camera_id":camera_id}
        files={"frame": ("frame.jpg", jpg_bytes, "image/jpeg")}

        t0 = time.perf_counter()
        res = client.post("/api/detect", data=data, files=files)
        res.raise_for_status()
        elapsed_ms = (time.perf_counter() - t0) * 1000

        if frame_sent > 1:
            total_ms += elapsed_ms    
        
        body = res.json()

        ids = [v["track_id"] for v in body["vehicles"]]
        unique_ids.update(ids)

        total_vehicles += len(body["vehicles"])

        if frame_sent <= 3:
            print(ids)

        frame_index += 1

print(f"frame sent : {frame_sent}")
print(f"avg vehicles per frame: {total_vehicles/frame_sent}")
print(f"unique IDs : {len(unique_ids)}")
print(f"avg request time : {total_ms / (frame_sent - 1)}")