import math
import argparse

import time
import cv2
from ultralytics import YOLO

p = argparse.ArgumentParser()
p.add_argument("--step", type=int, default=3)
p.add_argument("--side", type=int, default=640)
p.add_argument("--imgsz", type=int, default=640)
p.add_argument("--fp16", action="store_true")
p.add_argument("--tracker", type=str, default="bytetrack.yaml")
p.add_argument("--show", action="store_true")

a = p.parse_args()

model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")

sep_id = set()
frame_index = 0         
frames_processed = 0
total_boxes = 0
total_ms = 0.0
empty_frame = 0
total_bytes = 0
last = {}
jumps = 0

while True:
        ok, frame = cap.read()

        if not ok:
            break

        if frame_index % a.step != 0:
            frame_index+=1
            continue
        
        frames_processed += 1

        h,w = frame.shape[:2]
        scale = min(1, a.side/max(h,w))

        new_h = round(h*scale)
        new_w = round(w*scale)

        frame = cv2.resize(frame, (new_w, new_h))


        ok, buf = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
        if not ok:
            raise ValueError("imencode failed")

        total_bytes += len(buf)

        img = cv2.imdecode(buf, cv2.IMREAD_COLOR) 

        t0 = time.perf_counter()

        results = model.track(img, persist=True, verbose=False, classes=[2, 3, 5, 7],
            tracker=a.tracker, imgsz=a.imgsz, quantize=16 if a.fp16 else None)

        elapsed_ms = (time.perf_counter() - t0) * 1000

        if frames_processed > 1:
            total_ms += elapsed_ms
        
        frame_index += 1
        
        r = results[0]
        
        total_boxes += len(r.boxes)
        if r.boxes.id is not None:
            for track_id in r.boxes.id.int().tolist():
                sep_id.add(track_id)

            # inside the loop, for every box in this frame:
            for tid, (cx, cy, bw, bh) in zip(r.boxes.id.int().tolist(), r.boxes.xywh.tolist()):
                if tid in last:
                    px, py, pw, ph = last[tid]
                    dist = math.sqrt(((cx - px)**2) + ((cy - py)**2))                        # distance between (cx, cy) and (px, py)
                    size = max(pw,ph)                     # the bigger of pw and ph
                    if dist / size > 1:
                        jumps += 1
                last[tid] = (cx, cy, bw, bh)
        else:
            empty_frame +=1

        if a.show:
            image = r.plot()
            cv2.imshow("CCTS", cv2.resize(image, None, fx=0.5, fy=0.5))
            key = cv2.waitKey(100)

            if key == ord("q"):
                break
            if key == ord(" "):
                cv2.waitKey(0)
                                                                        
cap.release()
print(f"frames read : {frame_index}")
print(f"frames processed : {frames_processed}")
print(f"avg boxes per processed frame	 : {total_boxes/frames_processed}")
print(f"unique IDs : {len(sep_id)}")
print(f"empty frames : {empty_frame}")
print(f"KB per frame : {total_bytes / frames_processed / 1024:.0f}")
print(f"avg ms per track call : {total_ms/(frames_processed-1)}")
print(f"frames per ID : {total_boxes/len(sep_id)}")
print(f"Total IDs switch : {jumps}")
print(vars(a))