import time
import cv2
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

cap = cv2.VideoCapture("C:/Users/Surap/Downloads/13450758_1080_1920_30fps.mp4")


sep_id = set()
STEP = 8
frame_index = 0         
frames_processed = 0
total_boxes = 0
total_ms = 0.0
empty_frame = 0

while True:
    ok, frame = cap.read()

    if not ok:
        break

    if frame_index % STEP != 0:
        frame_index+=1
        continue
    frames_processed += 1

    t0 = time.perf_counter()

    results = model.track(frame, persist=True, verbose=False, classes=[2, 3, 5, 7], tracker="bytetrack.yaml")
    
    elapsed_ms = (time.perf_counter() - t0) * 1000
    if frames_processed > 1:
        total_ms += elapsed_ms
    

    frame_index += 1
    
    r = results[0]

    total_boxes += len(r.boxes)
    if r.boxes.id is not None:
        for track_id in r.boxes.id.int().tolist():
            sep_id.add(track_id)
    else:
        empty_frame +=1
    
    img = r.plot()                                      
    small = cv2.resize(img, None, fx=0.5, fy=0.5)    
    cv2.imshow("CCTS", small)                       
    if cv2.waitKey(1) == ord("q"):                   
        break

cap.release()
cv2.destroyAllWindows()
print(f"frames read : {frame_index}")
print(f"frames processed : {frames_processed}")
print(f"avg boxes per processed frame	 : {total_boxes/frames_processed}")
print(f"unique IDs : {len(sep_id)}")
print(f"empty frames : {empty_frame}")
print(f"avg ms per track call : {total_ms/(frames_processed-1)}")